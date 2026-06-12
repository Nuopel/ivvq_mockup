# Python Examples

This folder contains the runnable reference examples for WBS3.

The examples are deliberately small and linear. They are meant to explain the
signal chain step by step, not to become a notebook replacement.

## WBS3 Example Flow

1. [`01_lfm_chirp_generation.py`](./01_lfm_chirp_generation.py)
   - defines the transmit signal parameters
   - generates the LFM chirp in real passband and complex baseband form
   - prints the derived quantities
   - plots the pulse and its window/spectrum if Matplotlib is available

2. [`02_free_field_echo_simulation.py`](./02_free_field_echo_simulation.py)
   - defines a sonar position and one point target
   - simulates the raw delayed echo
   - prints range, delay, and sample index
   - plots the transmit pulse and the received echo

3. [`03_matched_filter_range_compression.py`](./03_matched_filter_range_compression.py)
   - takes a real passband chirp and real echo
   - demodulates both signals into complex I/Q baseband
   - performs matched filtering and range compression
   - detects the strongest peak
   - prints the estimated range, range error, and phase check
   - uses a small multi-target scene and deterministic noise
   - plots the real and I/Q signals plus the compressed profile

## Running

Run them from an environment where `ivvq_sonar` is installed:

```bash
python code/python/examples/01_lfm_chirp_generation.py
python code/python/examples/02_free_field_echo_simulation.py
python code/python/examples/03_matched_filter_range_compression.py
```

The scripts are batch-safe. If Matplotlib is unavailable, they still print the
key quantities and exit cleanly.
