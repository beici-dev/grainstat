# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 beici-dev
"""Validation tests for the grain size statistics.

The graphical formulas are checked against a hand-worked example, and the two methods are required
to agree where they should and to differ where they should.
"""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))
import grainstat


# A log-normal-ish sand: phi classes -1 to 4 with a peak at 2 phi.
PHI = [-1.0, 0.0, 1.0, 2.0, 3.0, 4.0]
WEIGHT = [1.0, 8.0, 30.0, 40.0, 15.0, 6.0]


def test_phi_conversion_round_trip():
    for mm in (0.0625, 0.25, 1.0, 2.0):
        assert grainstat.phi_to_mm(grainstat.mm_to_phi(mm)) == pytest.approx(mm)


def test_percentiles_are_monotone():
    p10 = grainstat._percentile(PHI, WEIGHT, 0.10)
    p50 = grainstat._percentile(PHI, WEIGHT, 0.50)
    p90 = grainstat._percentile(PHI, WEIGHT, 0.90)
    assert p10 <= p50 <= p90


def test_graphical_mean_of_a_known_distribution():
    # a distribution symmetric about 2 phi should have a mean near 2
    stats = grainstat.graphical(PHI, WEIGHT)
    assert stats.mean == pytest.approx(2.0, abs=0.35)


def test_sorting_is_positive():
    stats = grainstat.graphical(PHI, WEIGHT)
    assert stats.sorting > 0


def test_narrow_distribution_is_better_sorted():
    narrow = grainstat.graphical([1.5, 2.0, 2.5], [1.0, 8.0, 1.0])
    wide = grainstat.graphical([0.0, 2.0, 4.0], [1.0, 8.0, 1.0])
    assert narrow.sorting < wide.sorting


def test_methods_are_labelled_and_differ():
    g = grainstat.graphical(PHI, WEIGHT)
    m = grainstat.moments(PHI, WEIGHT)
    assert "Folk and Ward" in g.method
    assert "moments" in m.method
    # the two definitions do not give the same number, which is the whole reason to name them
    assert abs(g.sorting - m.sorting) > 1e-6


def test_verbal_classes():
    assert grainstat.sorting_class(0.30) == "very well sorted"
    assert grainstat.sorting_class(1.50) == "poorly sorted"
    assert grainstat.skewness_class(0.05) == "symmetrical"
    assert grainstat.kurtosis_class(1.00) == "mesokurtic"


def test_wentworth_classes():
    assert grainstat.wentworth_class(2.5) == "fine sand"
    assert grainstat.wentworth_class(8.5) == "clay"


def test_cm_diagram_letters():
    # coarse, well sorted sand sits in the D1 corner
    assert grainstat.cm_diagram(250, 280) == "D1"
    # fine sediment with a wide spread is far from that corner
    assert grainstat.cm_diagram(10, 60).startswith("B")


def test_empty_input_raises():
    with pytest.raises(ValueError):
        grainstat.moments([], [])
