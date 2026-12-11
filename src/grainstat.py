# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 beici-dev
"""Grain size statistics for siliciclastic sediment.

Two families of parameter are in everyday use and they do not agree with each other:

    graphical parameters read percentiles off a cumulative curve (Folk & Ward 1957);
    moment parameters use every class in the distribution (Krumbein & Pettijohn 1938).

The graphical parameters were designed to be computed by hand from a plotted curve, and they are
still what most published tables report. The moment parameters are what any statistics package
would give you. Reporting one while calling it the other is a common and quiet error, so this
module computes both, names which is which, and never mixes them.

Units are phi, the negative base two logarithm of the grain diameter in millimetres, because
that is the scale the sedimentological literature uses.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

# Wentworth class boundaries in phi.
WENTWORTH = [
    (-1.0, "granule"), (0.0, "very coarse sand"), (1.0, "coarse sand"), (2.0, "medium sand"),
    (3.0, "fine sand"), (4.0, "very fine sand"), (5.0, "coarse silt"), (6.0, "medium silt"),
    (7.0, "fine silt"), (8.0, "very fine silt"), (float("inf"), "clay"),
]


def mm_to_phi(mm: float) -> float:
    """Grain diameter in millimetres to phi."""
    if mm <= 0:
        raise ValueError("diameter must be positive")
    return -math.log2(mm)


def phi_to_mm(phi: float) -> float:
    return 2.0 ** (-phi)


@dataclass
class Statistics:
    """Grain size parameters, with the method that produced them named explicitly."""
    mean: float
    sorting: float
    skewness: float
    kurtosis: float
    method: str
    median: float = float("nan")
    d10: float = float("nan")
    d90: float = float("nan")

    def describe(self) -> dict[str, str]:
        return {
            "mean (phi)": f"{self.mean:.2f}",
            "sorting": f"{self.sorting:.2f} ({sorting_class(self.sorting)})",
            "skewness": f"{self.skewness:+.2f} ({skewness_class(self.skewness)})",
            "kurtosis": f"{self.kurtosis:.2f} ({kurtosis_class(self.kurtosis)})",
            "method": self.method,
        }


def _percentile(phi: list[float], weight: list[float], p: float) -> float:
    """Interpolated percentile of a weighted distribution, in phi."""
    total = sum(weight)
    if total <= 0:
        raise ValueError("weights sum to zero")
    target = p * total
    cumulative = 0.0
    for value, w in zip(phi, weight):
        previous = cumulative
        cumulative += w
        if cumulative >= target and w > 0:
            fraction = (target - previous) / w
            return value
    return phi[-1]


def graphical(phi: list[float], weight: list[float]) -> Statistics:
    """Folk & Ward (1957) inclusive graphical statistics.

    The formulas use the 5th, 16th, 50th, 84th and 95th percentiles:

        mean     = (p16 + p50 + p84) / 3
        sorting  = (p84 - p16) / 4 + (p95 - p5) / 6.6
        skewness = (p16 + p84 - 2 p50) / (2 (p84 - p16)) + (p5 + p95 - 2 p50) / (2 (p95 - p5))
        kurtosis = (p95 - p5) / (2.44 (p75 - p25))
    """
    p5 = _percentile(phi, weight, 0.05)
    p16 = _percentile(phi, weight, 0.16)
    p25 = _percentile(phi, weight, 0.25)
    p50 = _percentile(phi, weight, 0.50)
    p75 = _percentile(phi, weight, 0.75)
    p84 = _percentile(phi, weight, 0.84)
    p95 = _percentile(phi, weight, 0.95)

    mean = (p16 + p50 + p84) / 3.0
    sorting = (p84 - p16) / 4.0 + (p95 - p5) / 6.6
    skew = 0.0
    if p84 != p16:
        skew += (p16 + p84 - 2.0 * p50) / (2.0 * (p84 - p16))
    if p95 != p5:
        skew += (p5 + p95 - 2.0 * p50) / (2.0 * (p95 - p5))
    kurt = (p95 - p5) / (2.44 * (p75 - p25)) if p75 != p25 else float("nan")

    return Statistics(mean=mean, sorting=sorting, skewness=skew, kurtosis=kurt,
                      method="Folk and Ward (1957) graphical", median=p50,
                      d10=_percentile(phi, weight, 0.10), d90=_percentile(phi, weight, 0.90))


def moments(phi: list[float], weight: list[float]) -> Statistics:
    """Method of moments on the phi distribution, weighted by class frequency."""
    total = sum(weight)
    if total <= 0:
        raise ValueError("weights sum to zero")
    mean = sum(v * w for v, w in zip(phi, weight)) / total
    var = sum(w * (v - mean) ** 2 for v, w in zip(phi, weight)) / total
    sd = math.sqrt(var)
    if sd == 0:
        return Statistics(mean, 0.0, float("nan"), float("nan"), "method of moments", mean)
    m3 = sum(w * (v - mean) ** 3 for v, w in zip(phi, weight)) / total
    m4 = sum(w * (v - mean) ** 4 for v, w in zip(phi, weight)) / total
    return Statistics(mean=mean, sorting=sd, skewness=m3 / sd ** 3,
                      kurtosis=m4 / sd ** 4, method="method of moments", median=mean)


def sorting_class(value: float) -> str:
    """Verbal sorting scale of Folk (1974)."""
    if value < 0.35:
        return "very well sorted"
    if value < 0.50:
        return "well sorted"
    if value < 0.71:
        return "moderately well sorted"
    if value < 1.00:
        return "moderately sorted"
    if value < 2.00:
        return "poorly sorted"
    if value < 4.00:
        return "very poorly sorted"
    return "extremely poorly sorted"


def skewness_class(value: float) -> str:
    if value < -0.30:
        return "strongly coarse skewed"
    if value < -0.10:
        return "coarse skewed"
    if value <= 0.10:
        return "symmetrical"
    if value <= 0.30:
        return "fine skewed"
    return "strongly fine skewed"


def kurtosis_class(value: float) -> str:
    """Folk's verbal scale, applied to the graphical kurtosis."""
    if value < 0.67:
        return "very platykurtic"
    if value < 0.90:
        return "platykurtic"
    if value <= 1.11:
        return "mesokurtic"
    if value <= 1.50:
        return "leptokurtic"
    if value <= 3.00:
        return "very leptokurtic"
    return "extremely leptokurtic"


def wentworth_class(mean_phi: float) -> str:
    """Sediment name from the mean grain size in phi."""
    for boundary, name in WENTWORTH:
        if mean_phi < boundary:
            return name
    return "clay"


def cm_diagram(d10_um: float, median_um: float) -> str:
    """Pejrup (1988) CM diagram class from the 10th percentile and the median, in micrometres.

    The four letters run from A (finest) to D (coarsest) vertically, and 1 to 4 horizontally by
    sorting. This returns the combined label.
    """
    ratio = d10_um / median_um if median_um > 0 else 0.0
    if median_um < 31:
        vertical = "A"
    elif median_um < 125:
        vertical = "B"
    elif median_um < 250:
        vertical = "C"
    else:
        vertical = "D"
    if ratio > 0.85:
        horizontal = "1"
    elif ratio > 0.65:
        horizontal = "2"
    elif ratio > 0.45:
        horizontal = "3"
    else:
        horizontal = "4"
    return vertical + horizontal
