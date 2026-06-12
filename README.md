# IVVQ Sonar Demonstrator

This repository contains a minimal sonar demonstrator used to structure an
IVVQ-style validation flow across Matlab, Python, and C++.

The project focuses on a small, physically meaningful chain:

```text
chirp generation -> delayed echo -> matched filtering -> range estimate
```

## Overview

The delivered scope is intentionally small:

- monostatic free-field sonar
- deterministic reference scenarios
- Matlab, Python, and C++ implementations of the same core chain
- cross-language validation on a shared `20 m` reference scene
- a separate C++ benchmark scene for correlation backend comparison

This is not a full operational sonar system. It is a compact demonstrator for
validation, comparison, and delivery traceability.

## What Is Included

The development follows a WBS, short for Work Breakdown Structure. A WBS is a
structured way to split a project into clear blocks: each block defines a
piece of work, its scope, and its expected outcome.

In this repository, the WBS chain is:

- `WBS2` builds the Matlab reference package, with tests, examples, and toolbox
  packaging
- `WBS3` builds the Python reference package, with tests, examples, and
  packaging
- `WBS4` builds the C++ reference library, with tests, examples, and the
  backend benchmark
- `WBS5` defines how the implementation is validated: scenarios, metrics,
  baselines, and report rules
- `WBS6` automates the validation flow: local runner, CI workflow, logs,
  report, and artifacts
- `WBS7` closes the project: final review, delivery dossier, and acceptance
  statement

Read in order, the WBS blocks describe the full project lifecycle:

- build the code
- define how to validate it
- automate the validation
- freeze and deliver the result

## Repository Layout

The repository is split into three main areas:

- [`code/`](./code) contains the implementation side
- [`wbs/`](./wbs) contains the validation, automation, and delivery plans
- [`scripts/`](./scripts) contains the local automation entry points
- [`artifacts/`](./artifacts) contains generated validation outputs and delivery evidence

The code area is organized by language:

- [`code/matlab/`](./code/matlab) for the Matlab reference package
- [`code/python/`](./code/python) for the Python reference package
- [`code/cpp/`](./code/cpp) for the C++ reference library, examples, tests, and benchmark

The `code/` folder is itself a nested Git repository. It carries the
implementation history separately from the top-level WBS and delivery
documentation.

The technical flow is intentionally simple:

```text
Matlab / Python / C++
  -> shared 20 m validation scene
  -> validation report and artifacts
  -> separate C++ benchmark scene for backend comparison
```

The validation path is not the same as the benchmark path:

- validation uses the shared `20 m` reference scene across languages
- benchmarking uses the dedicated C++ correlation scene
- both flows are kept separate in `WBS5`, `WBS6`, and the reports
- generated artifacts live under `artifacts/` and can be regenerated from the
  runner

## What Is Validated

The validation scope covers:

- signal generation conventions
- free-field echo simulation
- matched filtering and peak-based range estimation
- real passband to IQ/baseband bridge behavior
- cross-language consistency on the shared `20 m` reference scene
- separate C++ backend performance comparison

## Validation Summary

The current validation status is:

- Matlab reference chain: PASS
- Python reference chain: PASS
- C++ reference chain: PASS
- real passband to IQ/baseband bridge: PASS
- C++ backend benchmark: PASS, separated from functional validation
- consolidated WBS6 run: PASS

## How To Run

### Matlab

Use the Matlab package and tests under [`code/matlab`](./code/matlab). The
package README explains setup, packaging, tests, and example execution.

### Python

Use the Python package and tests under [`code/python`](./code/python). The
package README explains installation, tests, examples, and the package layout.

### C++

Use the C++ library, tests, and examples under [`code/cpp`](./code/cpp). The
C++ README explains build, tests, examples, and the benchmark split.

### Full Local Validation

Run the WBS6 orchestration runner:

```bash
python3 scripts/wbs6_runner.py --with-benchmark --collect-all
```

Optional flags:

- `--skip-matlab`
- `--skip-cpp`
- `--require-matlab`
- `--skip-matlab --skip-cpp`

The runner writes logs, metrics, and a validation report under `artifacts/`.

## What Is Out Of Scope

- full sonar qualification
- operational ocean propagation modeling
- array processing and SAS variants
- production-grade CI infrastructure beyond the demonstrator scope
- future UI or JUCE integration, unless added later as a separate layer

## Why This Exists

The goal is not to maximize sonar realism. The goal is to keep a compact,
traceable, reproducible demonstrator that can be validated across multiple
languages and later automated in CI.

## Open Directions

- stronger non-regression with frozen baselines and drift detection between commits
- richer metrics and baselines, including range error, phase error, peak error,
  and backend speed ratios
- a sturdier CI story for Matlab on GitHub Actions; the local runner already
  works, but GitHub execution depends on the available Matlab setup
- a future v2 demonstrator with better scenarios, more realistic noise, more
  backend comparisons, and clearer reporting
