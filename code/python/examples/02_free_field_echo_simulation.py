"""WBS3.5 example: free-field echo simulation.

Aim
---
Take the WBS3.4 transmit chirp and simulate the raw received echo from a
single point target in free field.

Steps
-----
1. Define the sonar location, target location, and chirp parameters.
2. Generate a real passband transmit chirp.
3. Simulate the delayed return with optional spreading loss and noise.
4. Print the target range, delay, sample index, and amplitude.
5. Plot the transmitted pulse and the raw received echo if Matplotlib is
   available.

Analysis
--------
- The raw echo is not pulse compression.
- The clean echo magnitude is simply ``abs(samples)`` before matched filtering.
- The main check is that the delayed pulse appears at the expected sample.
"""

from __future__ import annotations

import os
import tempfile

import numpy as np

from ivvq_sonar import PointTarget, Position, SignalParameters, generate_real_lfm_chirp, simulate_free_field_echoes


def main() -> None:
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=100_000.0,
        carrier_frequency=25_000.0,
        bandwidth=10_000.0,
        duration=0.01,
    )
    chirp = generate_real_lfm_chirp(params, window="hann")

    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 15.0), reflectivity=1.0, label="15 m target")
    echo = simulate_free_field_echoes(chirp, sonar, [target], spreading_model="none")

    print("WBS3.5 - Free-field echo simulation")
    print(f"target range:       {echo.ranges[0]:.3f} m")
    print(f"two-way delay:      {echo.delays[0] * 1e3:.3f} ms")
    print(f"delay sample index: {echo.delay_samples[0]}")
    print(f"echo amplitude:     {echo.amplitudes[0]}")
    print(f"clean echo peak:    {np.max(np.abs(echo.samples)):.3f}")

    mpl_config_dir = os.path.join(tempfile.gettempdir(), "matplotlib")
    os.makedirs(mpl_config_dir, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", mpl_config_dir)

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return

    figure, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=False)
    figure.suptitle("WBS3.5 - Free-field echo simulation")

    axes[0].plot(chirp.time * 1e3, chirp.samples)
    axes[0].set_title("Transmitted LFM chirp")
    axes[0].set_xlabel("time [ms]")
    axes[0].set_ylabel("amplitude")
    axes[0].grid(alpha=0.3)

    axes[1].plot(echo.time * 1e3, echo.samples, label="raw echo")
    axes[1].axvline(echo.delays[0] * 1e3, color="k", linestyle="--", linewidth=0.9, label="expected delay")
    axes[1].set_title("Raw received echo before matched filtering")
    axes[1].set_xlabel("time [ms]")
    axes[1].set_ylabel("amplitude")
    axes[1].grid(alpha=0.3)
    axes[1].legend(loc="upper right")

    figure.tight_layout()
    backend = plt.get_backend().lower()
    if backend not in {"agg", "pdf", "ps", "svg"}:
        plt.show()


if __name__ == "__main__":
    main()
