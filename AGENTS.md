# AGENTS.md

Instructions for anyone working in this repository, human or model.

## What this is

Grain size statistics for siliciclastic sediments.

## Run it

```
python -m pytest tests -q
```

**Verify before you claim a change works:** All tests pass.

## Rules

- The Folk and Ward formulas are implemented as published; cite them where used.

## Do not

- Do not change a percentile convention without saying so in the docstring.

## Licence

Apache-2.0 — copyright beici-dev.
