# IVVQ Python Package

This folder contains the Python reference package for the minimal IVVQ sonar
demonstrator.

## Context

The Python layer is the high-level reference implementation for the WBS3
block. It mirrors the same minimal sonar chain used by Matlab:

```text
chirp generation -> delayed echo -> matched filtering -> range estimate
```

## Architecture

```text
code/python/
├── pyproject.toml
├── examples/
│   ├── README.md
│   ├── 01_lfm_chirp_generation.py
│   ├── 02_free_field_echo_simulation.py
│   ├── 03_matched_filter_range_compression.py
├── src/
│   └── ivvq_sonar/
│       ├── __init__.py
│       ├── detection.py
│       ├── geometry.py
│       ├── propagation.py
│       ├── processing.py
│       ├── signal_utils.py
│       └── signals.py
└── tests/
    └── wbs3_run_tests.py
```

## Package

The package name is `ivvq_sonar`.

Public entry point:

- `ivvq_sonar.normalize_signal`
- `ivvq_sonar.Position`
- `ivvq_sonar.PointTarget`
- `ivvq_sonar.SignalParameters`
- `ivvq_sonar.generate_lfm_chirp`
- `ivvq_sonar.generate_real_lfm_chirp`
- `ivvq_sonar.demodulate_to_complex_baseband`
- `ivvq_sonar.simulate_free_field_echoes`
- `ivvq_sonar.range_compress`
- `ivvq_sonar.detect_strongest_peak`

## Installation

The package uses Python 3.11+ and depends on:

- `numpy`

Optional development extras:

- `pytest`
- `pytest-benchmark`
- `pytest-cov`
- `ruff`
- `mypy`
- `sphinx`
- `sphinx-rtd-theme`

Create and activate a Python 3.11 virtual environment with `uv`:

```bash
cd /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/python
uv venv --python 3.11 .venv
source .venv/bin/activate
```

Install this package in editable mode with development extras:

```bash
uv pip install -e .[dev]
```

If you only want the runtime package, omit the development extra:

```bash
uv pip install -e .
```

Check the installation with:

```bash
uv pip list
python -c "import ivvq_sonar"
```

## Tests

Run the test suite with:

```bash
cd /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/python
pytest
```

Or run the consolidated WBS3 test runner:

```bash
python tests/wbs3_run_tests.py
```

The current WBS3 coverage includes:

- signal normalization and edge cases
- signal parameter helpers
- LFM chirp generation
- real-to-IQ baseband demodulation
- free-field echo simulation
- matched filtering and range compression
- strongest-peak detection
- real passband chirp generation
- window behavior
- Nyquist-limit checks

## Examples

See [`examples/README.md`](./examples/README.md) for the example flow.

Run the chirp example from a shell where the package is installed:

```bash
python code/python/examples/01_lfm_chirp_generation.py
```

Run the echo example with:

```bash
python code/python/examples/02_free_field_echo_simulation.py
```

Run the compression / detection example with:

```bash
python code/python/examples/03_matched_filter_range_compression.py
```

This layer is now complete in its current reference scope: implementation,
tests, examples, and documentation are all in place.

## Notes

- `src/` contains the runtime package
- `tests/` contains `pytest` tests
- `tests/wbs3_run_tests.py` is the consolidated test entry point
- the package is a normal package, not a namespace package
- the modern packaging entry point is `pyproject.toml`
