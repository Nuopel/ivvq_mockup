# IVVQ C++ Package

This folder contains the C++ reference implementation for WBS4.

The C++ layer mirrors the same minimal sonar chain used by the Python
reference implementation:

```text
chirp generation -> delayed echo -> matched filtering -> range estimate
```

## Layout

```text
code/cpp/
├── CMakeLists.txt
├── include/
│   └── ivvq_sonar/
├── src/
├── tests/
└── examples/
```

The example-specific guide lives in [`examples/README.md`](./examples/README.md).

## Current Scope

WBS4.9 adds the correlation backend comparison layer on top of the full C++
reference chain. The examples now also include a small benchmark that compares
direct, optimized, and FFT-based matched filtering.
The range example now starts from a real passband chirp, demodulates it to
IQ/baseband explicitly, and then runs the complex matched-filter chain on the
shared `20 m` reference scene.

## Build

Configure the project:

```bash
cmake -S /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp -B /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build
```

Build it:

```bash
cmake --build /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build
```

Run the chirp example:

```bash
/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build/ivvq_sonar_chirp_example
```

Run the echo example:

```bash
/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build/ivvq_sonar_echo_example
```

Run the range example:

```bash
/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build/ivvq_sonar_range_example
```

This example is the cross-language validation case. The separate benchmark
target remains the performance comparison case.

Run the correlation benchmark:

```bash
/media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build/ivvq_sonar_correlation_benchmark
```

Run the full test suite through the `check` target:

```bash
cmake --build /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build --target check
```

Or call CTest directly:

```bash
ctest --test-dir /media/nuopel/DATA/ProjectsAndTools/5_Templates/ivvq/code/cpp/build --output-on-failure
```

## Notes

- `include/` will hold the public headers
- `src/` will hold the implementations
- `tests/` will hold the unit tests
- `examples/` will hold small runnable drivers
- [`examples/README.md`](./examples/README.md) explains how to run the
  examples and what each one demonstrates
- `ivvq_sonar` is the runtime library target
- `ivvq_sonar_chirp_example` is the chirp example target
- `ivvq_sonar_echo_example` is the echo example target
- `ivvq_sonar_range_example` is the range example target
- `ivvq_sonar_correlation_benchmark` is the correlation comparison example target
- `ivvq_sonar_chirp_test` is the chirp test target
- `ivvq_sonar_echo_test` is the echo test target
- `ivvq_sonar_processing_test` is the matched-filter and range test target
- `ivvq_sonar_correlation_backend_test` is the backend comparison test target
- `ivvq_sonar_signal_utils_test` is the signal utility test target
- the tests use the Debian `libgtest-dev` package and the familiar `TEST(...)`
  style
- `ivvq_sonar_smoke_example` is the example target
- `ivvq_sonar_smoke_test` is the test target
- `check` is the consolidated test target
