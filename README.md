# grainstat

Grain size statistics for siliciclastic sediment, with the two parameter families kept apart.

[![site](https://img.shields.io/badge/all%20five%20tools-one%20page-0a6b7c)](https://beici-dev.github.io/beici-dev/)
[![ci](https://github.com/beici-dev/grainstat/actions/workflows/ci.yml/badge.svg)](https://github.com/beici-dev/grainstat/actions/workflows/ci.yml)
![licence](https://img.shields.io/badge/licence-MIT-blue)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/beici-dev/grainstat/blob/main/grain-size-in-thirty-seconds.ipynb)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24985394.svg)](https://doi.org/10.5281/zenodo.24985394)

![Figure 1. Grain-size parameters for the notebook sample, computed by both families.](docs/overview.png)

*Figure 1. Cumulative curve and the four grain-size parameters for the notebook sample, computed as Folk–Ward graphical statistics and as method-of-moments statistics. The two families disagree on the sediment name; every result carries the method that produced it.*

## Why this exists

Two families of grain size parameter are in everyday use and they do not agree:

- **graphical parameters** read five percentiles off a cumulative curve (Folk & Ward 1957);
- **moment parameters** use every class in the distribution.

They give different numbers for the same sample. Reporting one while labelling it the other is a
common and quiet error in the literature, because both are usually called "mean", "sorting",
"skewness" and "kurtosis".

This module computes both, requires you to say which you want, and puts the method name in the
result object so it cannot be lost on the way to a table.

## Three ways to use it

| | what you need | what you get |
| --- | --- | --- |
| **Read it here on GitHub** | nothing | the code and the outputs it produced |
| **Run it on Colab** | a Google account | an editable copy that runs in the browser |
| **Run it locally** | Python 3.10 or later | the same, on your own machine |

The notebook committed here has its outputs saved, so the GitHub view shows what the code produces
without running anything. The Colab link is a convenience rather than an archive: it depends on an
undocumented Google URL scheme and now asks for a sign-in. The durable copies are this repository and
the DOI-archived release, both of which will outlast any of the three routes above.

To run it locally:

    pip install -e ".[test]"
    jupyter lab grain-size-in-thirty-seconds.ipynb

### Try it without installing anything

[Open the notebook in Colab](https://colab.research.google.com/github/beici-dev/grainstat/blob/main/grain-size-in-thirty-seconds.ipynb) - it reads a weight table, prints both parameter families side by
side, and draws the cumulative curve the graphical parameters are read from.

On the sample in that notebook the two methods disagree about the sediment name: fine sand by Folk
and Ward, medium sand by moments. That is the whole reason this library exists.

## Use

    import grainstat

    phi = [-1.0, 0.0, 1.0, 2.0, 3.0, 4.0]
    weight = [1.0, 8.0, 30.0, 40.0, 15.0, 6.0]

    print(grainstat.graphical(phi, weight).describe())
    print(grainstat.moments(phi, weight).describe())

Also included: Wentworth class names, Folk's verbal scales for sorting, skewness and kurtosis, and
the Pejrup CM diagram class.

## The formulas

Folk & Ward (1957), inclusive graphic statistics, from the 5th, 16th, 50th, 84th and 95th
percentiles of the cumulative curve:

    mean     = (p16 + p50 + p84) / 3
    sorting  = (p84 - p16) / 4 + (p95 - p5) / 6.6
    skewness = (p16 + p84 - 2 p50) / (2 (p84 - p16)) + (p5 + p95 - 2 p50) / (2 (p95 - p5))
    kurtosis = (p95 - p5) / (2.44 (p75 - p25))

Moment statistics are the ordinary weighted moments of the phi distribution, with sorting as the
standard deviation.

## What this does not do

No graphic output, no unmixing of overlapping populations, and no handling of sieve-to-laser
instrument offsets, which are a real problem in compiled datasets and are not a statistics question.

## Run it

    python -m venv .venv
    .venv/Scripts/activate
    pip install pytest
    pytest tests -q

## Cite it

The concept DOI always resolves to the most recent version:

    beici-dev (2026). grainstat: grain size statistics for siliciclastic sediment.
    Zenodo. https://doi.org/10.5281/zenodo.24985394

This release specifically:

    https://doi.org/10.5281/zenodo.24985394

If you need the exact artefact you used, cite the version DOI. If you want to point at the project,
cite the concept DOI.

## Related

- [minform](https://github.com/beici-dev/minform) - [doi:10.5281/zenodo.25011912](https://doi.org/10.5281/zenodo.25011912). Mineral formula recalculation from microprobe analyses.
- [bc-prospectivity](https://github.com/beici-dev/bc-prospectivity) - preprint, [doi:10.5281/zenodo.25000642](https://doi.org/10.5281/zenodo.25000642). Three inflations in spatial machine learning, measured on three public spatial tasks.
- [sedchem](https://github.com/beici-dev/sedchem) - [doi:10.5281/zenodo.24984737](https://doi.org/10.5281/zenodo.24984737). A harmonised compilation of marine sediment geochemistry from PANGAEA.
- [petrocalc](https://github.com/beici-dev/petrocalc) - [doi:10.5281/zenodo.24985366](https://doi.org/10.5281/zenodo.24985366). Standard petrological calculations, validated against the literature.

All of them are by the same author and share one idea: a number is only worth reporting if someone can check it.

## References

- Folk & Ward (1957). Brazos River bar: a study in the significance of grain size parameters.
  Journal of Sedimentary Petrology 27, 3-26.
- Folk (1974). Petrology of Sedimentary Rocks.
- Krumbein & Pettijohn (1938). Manual of Sedimentary Petrography.
- Pejrup (1988). The triangular diagram used for classification of estuarine sediments.
