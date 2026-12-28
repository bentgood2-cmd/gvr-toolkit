# Installation

## Requirements

- Python ≥ 3.9
- `numpy` ≥ 1.24 and `scipy` ≥ 1.10 (pulled in automatically; used by the physics,
  epidemiology, and ethics studies). The `core` and `gate` modules themselves are pure
  standard library.

## From the source tree

```bash
cd gvr-toolkit
python -m pip install .
```

Optional extras:

```bash
python -m pip install ".[viz]"   # matplotlib + markdown: charts and doc rendering
python -m pip install ".[dev]"   # pytest, hypothesis and mpmath for the test suite
```

## Editable / development install

```bash
python -m pip install -e ".[dev]"
pytest -q                          # runs the 50 tests in tests/
```

## Building a distribution

```bash
python -m pip install build
python -m build                    # creates dist/*.whl and dist/*.tar.gz
```

## Verifying the install

```bash
python -c "import gvr; print(gvr.__version__)"
gvr-demo code_repair               # or: physics | epidemiology | ethics | all
```

## Notes

- The installed package contains the reusable framework (`gvr/`) and the four domain
  studies. The full research archive (machine-code neural nets, 13-language repair,
  QuixBugs, the difficulty rungs, the more-itertools contribution, charts, and the
  compiled report) lives under `experiments/` in the source tree and is **not**
  installed as an import target — browse it directly.
- No network access is required at runtime. The more-itertools contribution work under
  `experiments/` expects a local clone of that repository if you want to re-run it.

## Optional: the companion symmetry study

`experiments/vpvnp/symmetry_sat.py` (SAT formula automorphism groups) needs two extra
packages that the toolkit itself does not depend on:

```bash
python -m pip install pynauty python-sat
```

The rest of `experiments/vpvnp/` needs only the core install plus `statsmodels` for one
confidence interval in `c1_triage.py`.
