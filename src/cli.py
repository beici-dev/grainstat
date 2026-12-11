# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 beici-dev
"""Command line entry point.

    grainstat weights.csv --cumulative
    grainstat weights.csv --phi

A grain size table is what a laboratory returns: class boundaries down the rows, one column per
sample. This reads that table directly. It reports both parameter families, because they do not
agree and the label on the output has to say which one produced it.
"""
import argparse
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import grainstat


def read_table(path):
    """Read a table of grain size weights, in phi or in micrometres."""
    p = pathlib.Path(path)
    with p.open(newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise SystemExit(f"{path} has no rows")
    header = [h for h in rows[0] if h]
    first = header[0]
    phi = [float(r[first]) for r in rows]
    samples = {h: [float(r[h]) for r in rows] for h in header[1:]}
    return phi, samples


def main(argv=None):
    ap = argparse.ArgumentParser(prog="grainstat", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="CSV, first column the class boundary in phi")
    ap.add_argument("--mm", action="store_true", help="the first column is in millimetres")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args(argv)

    if args.demo or not args.file:
        phi = [-1.0, 0.0, 1.0, 2.0, 3.0, 4.0]
        weight = [1.0, 8.0, 30.0, 40.0, 15.0, 6.0]
        for name, fn in (("Folk and Ward", grainstat.graphical), ("moments", grainstat.moments)):
            s = fn(phi, weight)
            print(f"{name:<14} mean {s.mean:6.2f}  sorting {s.sorting:5.2f} ({grainstat.sorting_class(s.sorting)})")
        return 0

    phi, samples = read_table(args.file)
    if args.mm:
        phi = [grainstat.mm_to_phi(v) for v in phi]

    print(f"{'sample':<16}{'method':<15}{'mean':>7}{'sorting':>9}{'skew':>8}{'kurtosis':>10}")
    for name, weight in samples.items():
        for method, fn in (("graphical", grainstat.graphical), ("moments", grainstat.moments)):
            s = fn(phi, weight)
            print(f"{name:<16}{method:<15}{s.mean:>7.2f}{s.sorting:>9.2f}{s.skewness:>8.2f}{s.kurtosis:>10.2f}")
        print(f"{'':16}{grainstat.wentworth_class(grainstat.graphical(phi, weight).mean)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
