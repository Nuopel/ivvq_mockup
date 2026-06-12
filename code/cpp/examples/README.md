# C++ Examples

These examples are the runnable documentation for the C++ IVVQ reference
implementation.

## Available examples

- `ivvq_sonar_chirp_example`
  - prints the chirp parameter set and derived quantities
  - shows the rectangular and Hann edge amplitudes
  - checks the baseband chirp metadata
- `ivvq_sonar_echo_example`
  - builds a multi-target free-field echo scene
  - prints target range, delay, sample index, and amplitude
  - demonstrates deterministic seeded noise
- `ivvq_sonar_range_example`
  - starts from a real passband chirp and demodulates it to IQ/baseband
  - runs the full chain from demodulation to matched filtering
  - prints the strongest peak delay, range estimate, and demodulation error
- `ivvq_sonar_correlation_benchmark`
  - compares direct, optimized, and FFT-based correlation
  - prints speed and numerical-difference metrics
- `ivvq_sonar_smoke_example`
  - very small runtime sanity check
  - confirms the library can be called from a basic executable

## How to run

Build the project first:

```bash
cmake -S /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp -B /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build
cmake --build /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build
```

Then run any example directly:

```bash
/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build/ivvq_sonar_chirp_example
/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build/ivvq_sonar_echo_example
/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build/ivvq_sonar_range_example
```

## Notes

- the examples are intentionally console-oriented
- the output is deterministic when a seed is used
- these files double as lightweight documentation for the library API
