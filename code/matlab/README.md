# IVVQ Matlab Package

This folder contains the Matlab reference implementation for the minimal
sonar IVVQ demonstrator.

The code follows a small and explicit architecture:

- `src/+ivvq_sonar/` contains the runtime package namespace
- `tests/` contains the Matlab unit tests and the consolidated runner
- `examples/` contains runnable reference scripts for the WBS2 chain
- `setup_ivvq_sonar.m` adds only `src/` to the Matlab path
- `package_ivvq_sonar_toolbox.m` builds a distributable `.mltbx`

## Context

The Matlab block implements the WBS2 reference chain used by the IVVQ
dossier:

```text
chirp generation -> free-field echo -> matched filtering -> range estimate
```

The implementation stays intentionally minimal:

- monostatic geometry
- single-target or small multi-target examples
- free-field propagation
- matched-filter pulse compression
- deterministic unit tests

## What Is Included

Runtime package functions in `src/+ivvq_sonar/`:

- `signal_parameters`
- `generate_lfm_chirp`
- `generate_real_lfm_chirp`
- `demodulate_to_complex_baseband`
- `window_values`
- `distance`
- `two_way_delay_from_range`
- `spreading_amplitude`
- `simulate_free_field_echoes`
- `RangeCompression`
- `matched_filter`
- `range_compress`

Support files:

- `setup_ivvq_sonar.m`
- `src/ivvq_sonar_root.m`
- `package_ivvq_sonar_toolbox.m`

Tests:

- `tests/TestLfmChirpGeneration.m`
- `tests/TestFreeFieldEchoSimulation.m`
- `tests/TestRangeCompression.m`
- `tests/TestRealToIqBasebandRangeCompression.m`
- `tests/wbs2_run_tests.m`

Examples:

- `examples/wbs2_01_lfm_chirp_generation.m`
- `examples/wbs2_02_free_field_echo_simulation.m`
- `examples/wbs2_03_matched_filter_range_compression.m`
- `examples/wbs2_04_real_to_iq_baseband_range_compression.m` - supplementary real-to-IQ bridge

## Architecture

```text
code/matlab/
├── src/
│   ├── ivvq_sonar_root.m
│   └── +ivvq_sonar/
├── tests/
├── examples/
├── setup_ivvq_sonar.m
└── package_ivvq_sonar_toolbox.m
```

The package namespace is the core runtime interface. The examples and tests
live outside the runtime path and are loaded only when needed.

## Installation And Setup

### 1. Use the source tree directly

From a clean Matlab session, add the project helper folder and initialize the
package path:

```matlab
cd('/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/matlab')
setup_ivvq_sonar()
```

That adds only `code/matlab/src` to the Matlab path.

### 2. Build a toolbox

To create a distributable toolbox artifact:

```matlab
cd('/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/matlab')
package_ivvq_sonar_toolbox()
```

The default output is:

```text
code/matlab/dist/ivvq_sonar.mltbx
```

You can then install that toolbox from Matlab's Add-On Installer or by
opening the `.mltbx` file directly.

The `.mltbx` file is the direct release artifact. It is generated from the
source tree and can be kept, shared, or uploaded by CI.

## Running The Tests

The consolidated test runner is:

```matlab
cd('/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/matlab/tests')
wbs2_run_tests()
```

The runner executes the full WBS2 test set:

- chirp generation
- free-field echo simulation
- range compression

For batch execution, a typical command is:

```bash
HOME=/tmp MATLAB_PREFDIR=/tmp/matlab_prefs XDG_CONFIG_HOME=/tmp \
/home/nuopel/Documents/Software/bin/glnxa64/MATLAB -batch \
"cd('/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/matlab/tests'); wbs2_run_tests();"
```

## Running The Examples

Each example is a proper Matlab function and can be run directly:

```matlab
cd('/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/matlab/examples')
wbs2_01_lfm_chirp_generation()
wbs2_02_free_field_echo_simulation()
wbs2_03_matched_filter_range_compression()
wbs2_04_real_to_iq_baseband_range_compression()
```

Behavior:

- in desktop Matlab, the figures are shown
- in batch mode, figures are hidden and closed automatically

## Example Flow

The four examples follow the same progression as the WBS2 block:

1. `wbs2_01_lfm_chirp_generation`
   - transmit pulse definition
   - window comparison
   - spectrum inspection
2. `wbs2_02_free_field_echo_simulation`
   - target geometry
   - delayed echoes
   - raw received signal magnitude
3. `wbs2_03_matched_filter_range_compression`
   - matched filtering
   - range-compressed profile
   - peak-based range estimate
4. `wbs2_04_real_to_iq_baseband_range_compression`
   - real passband transmit pulse
   - IQ/baseband demodulation
   - complex matched filtering
   - phase and range inspection
   - supplementary bridge example, not a replacement for WBS2.4

## WBS2 Status

Implemented and validated:

- WBS2.2 signal generation
- WBS2.3 echo simulation
- WBS2.4 matched filtering and range estimate
- WBS2.5 consolidated unit tests
- WBS2.6 packaging and reuse

## Notes

- Keep `tests/` and `examples/` out of the runtime path.
- Prefer package calls through `ivvq_sonar.*` rather than flat scripts.
- Use `setup_ivvq_sonar.m` for development and `package_ivvq_sonar_toolbox.m`
  for distribution.
- The CI workflow at [`.github/workflows/matlab.yml`](../../.github/workflows/matlab.yml)
  runs `wbs2_run_tests()` and rebuilds `code/matlab/dist/ivvq_sonar.mltbx`.
