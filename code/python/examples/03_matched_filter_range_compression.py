"""WBS3.6 example: real pulse to complex baseband range compression.

Aim
---
Show the full receiver-side bridge used by the IVVQ sonar reference chain:
real passband transmit pulse -> real hydrophone echo -> IQ/baseband
demodulation -> matched filtering -> range estimate.

Steps
-----
1. Generate a real passband LFM chirp.
2. Simulate the real received echo from a single point target.
3. Convert the real chirp and echo into complex baseband IQ.
4. Apply matched filtering / range compression.
5. Detect the strongest peak and compare it with the sampled range.
6. Plot the real and IQ signals if Matplotlib is available.

Analysis
--------
- The real pulse is the physical transmit signal.
- The IQ step makes the coherent range-compression phase explicit.
- The strongest compressed peak should land on the sampled target range.
- The compressed magnitude should be narrow compared with the raw echo.
- Two extra targets and a small deterministic noise term make the example
  more representative of a real scene.
"""

from __future__ import annotations

import os
import tempfile

import numpy as np

from ivvq_sonar import (
    LfmChirp,
    PointTarget,
    Position,
    SignalParameters,
    detect_strongest_peak,
    demodulate_to_complex_baseband,
    generate_real_lfm_chirp,
    range_compress,
    simulate_free_field_echoes,
)


def _make_complex_chirp_from_iq(real_chirp: LfmChirp, iq_samples: np.ndarray) -> LfmChirp:
    return LfmChirp(
        time=real_chirp.time,
        samples=iq_samples,
        parameters=real_chirp.parameters,
        window=real_chirp.window,
        baseband=True,
        kind="complex_baseband",
    )


def _expected_phase(range_m: float, params: SignalParameters) -> complex:
    wavenumber = 2.0 * np.pi * params.carrier_frequency / params.sound_speed
    return np.exp(-1j * 2.0 * wavenumber * range_m)


def main() -> None:
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=200_000.0,
        carrier_frequency=30_000.0,
        bandwidth=20_000.0,
        duration=0.004,
    )
    lowpass_cutoff_hz = 0.65 * params.bandwidth
    real_chirp = generate_real_lfm_chirp(params, window="hann")

    sonar = Position(0.0, 0.0, 0.0)
    targets = [
        PointTarget(Position(0.0, 0.0, 20.0), reflectivity=1.0, label="20 m target"),
        PointTarget(Position(0.0, 0.0, 34.0), reflectivity=0.7, label="34 m target"),
        PointTarget(Position(0.0, 20.0, 30.0), reflectivity=0.5, label="36 m off-axis"),
    ]
    real_echo = simulate_free_field_echoes(
        real_chirp,
        sonar,
        targets,
        spreading_model="none",
        noise_std=2.0e-2,
        rng=np.random.default_rng(2026),
    )

    reference_iq = demodulate_to_complex_baseband(
        real_chirp.samples,
        sample_rate=params.sample_rate,
        carrier_frequency=params.carrier_frequency,
        lowpass_cutoff_hz=lowpass_cutoff_hz,
    )
    received_iq = demodulate_to_complex_baseband(
        real_echo.samples,
        sample_rate=params.sample_rate,
        carrier_frequency=params.carrier_frequency,
        lowpass_cutoff_hz=lowpass_cutoff_hz,
    )
    iq_chirp = _make_complex_chirp_from_iq(real_chirp, reference_iq)
    compressed = range_compress(received_iq, iq_chirp, normalize=False)
    detection = detect_strongest_peak(compressed, threshold=0.4)

    target_range = float(real_echo.ranges[0])
    effective_delay = real_echo.delay_samples[0] / params.sample_rate
    effective_range = 0.5 * params.sound_speed * effective_delay
    peak_index = int(np.argmin(np.abs(compressed.range_axis - effective_range)))
    peak_value = compressed.samples[peak_index]
    measured_phase = np.exp(1j * np.angle(peak_value))
    model_phase = _expected_phase(effective_range, params)
    phase_error = np.angle(measured_phase * np.conj(model_phase))
    normalized_profile = compressed.samples / np.max(np.abs(compressed.samples))

    print("WBS3.6 - Real pulse to complex baseband range compression")
    print(f"range resolution:      {params.range_resolution:.4f} m")
    print(f"noise std:             {2.0e-3:.3f}")
    print(f"sampled effective range:{effective_range:.3f} m")
    print(f"estimated range:       {detection.range_m:.3f} m")
    print(f"estimated delay:       {detection.delay * 1e3:.3f} ms")
    print(f"peak magnitude:        {detection.peak_magnitude:.3f}")
    print(f"range error:           {detection.range_error(effective_range):+.3f} m")
    print(f"peak phase error:      {phase_error:+.3f} rad")
    print(f"strongest peak index:   {detection.peak_index}")
    print()
    print("processing chain:")
    print("real passband chirp -> real echo -> demodulate to IQ -> matched filter")
    print("target summary:")
    for target, range_m, delay_s in zip(targets, real_echo.ranges, real_echo.delays):
        label = target.label or "target"
        print(f"{label:<16} range={range_m:6.3f} m  delay={delay_s * 1e3:7.3f} ms")

    mpl_config_dir = os.path.join(tempfile.gettempdir(), "matplotlib")
    os.makedirs(mpl_config_dir, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", mpl_config_dir)

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return

    figure, axes = plt.subplots(3, 2, figsize=(13.5, 10.0), constrained_layout=True)
    figure.suptitle("WBS3.6 - Real Pulse to Complex Baseband Peak")

    axes[0, 0].plot(real_chirp.time * 1e3, real_chirp.samples, color="tab:blue")
    axes[0, 0].set_title("(a) Real passband transmit chirp")
    axes[0, 0].set_xlabel("time [ms]")
    axes[0, 0].set_ylabel("amplitude")
    axes[0, 0].grid(alpha=0.3)

    axes[0, 1].plot(real_echo.time * 1e3, real_echo.samples, color="tab:orange")
    for target, delay in zip(targets, real_echo.delays):
        axes[0, 1].axvline(delay * 1e3, color="k", linestyle="--", linewidth=0.9)
        axes[0, 1].text(delay * 1e3, axes[0, 1].get_ylim()[1] * 0.85, target.label or "target", rotation=90, va="top", fontsize=8)
    axes[0, 1].set_title("(b) Real received echo")
    axes[0, 1].set_xlabel("time [ms]")
    axes[0, 1].set_ylabel("amplitude")
    axes[0, 1].grid(alpha=0.3)

    axes[1, 0].plot(real_chirp.time * 1e3, reference_iq.real, label="I")
    axes[1, 0].plot(real_chirp.time * 1e3, reference_iq.imag, label="Q", alpha=0.8)
    axes[1, 0].set_title("(c) Demodulated transmit chirp: complex baseband")
    axes[1, 0].set_xlabel("time [ms]")
    axes[1, 0].set_ylabel("I/Q amplitude")
    axes[1, 0].grid(alpha=0.3)
    axes[1, 0].legend(loc="upper right")

    axes[1, 1].plot(real_echo.time * 1e3, received_iq.real, label="I")
    axes[1, 1].plot(real_echo.time * 1e3, received_iq.imag, label="Q", alpha=0.8)
    for delay in real_echo.delays:
        axes[1, 1].axvline(delay * 1e3, color="k", linestyle="--", linewidth=0.9)
    axes[1, 1].set_title("(d) Demodulated received echo: complex baseband")
    axes[1, 1].set_xlabel("time [ms]")
    axes[1, 1].set_ylabel("I/Q amplitude")
    axes[1, 1].grid(alpha=0.3)
    axes[1, 1].legend(loc="upper right")

    axes[2, 0].plot(compressed.range_axis, np.abs(normalized_profile), color="tab:purple")
    for target, range_m in zip(targets, real_echo.ranges):
        axes[2, 0].axvline(range_m, color="k", linestyle="--", linewidth=0.9)
        axes[2, 0].text(range_m, axes[2, 0].get_ylim()[1] * 0.85, target.label or "target", rotation=90, va="top", fontsize=8)
    axes[2, 0].axvline(target_range, color="tab:red", linestyle=":", linewidth=1.1, label="primary target")
    axes[2, 0].set_xlim(max(0.0, np.min(real_echo.ranges) - 5.0), np.max(real_echo.ranges) + 5.0)
    axes[2, 0].set_title("(e) Complex range-compressed magnitude")
    axes[2, 0].set_xlabel("slant range [m]")
    axes[2, 0].set_ylabel("normalized magnitude")
    axes[2, 0].grid(alpha=0.3)
    axes[2, 0].legend(loc="upper right")

    phase_points = np.array([model_phase, measured_phase])
    axes[2, 1].axhline(0.0, color="0.6", linewidth=0.8)
    axes[2, 1].axvline(0.0, color="0.6", linewidth=0.8)
    axes[2, 1].plot(phase_points.real, phase_points.imag, "o", markersize=8)
    axes[2, 1].text(model_phase.real, model_phase.imag, " expected", va="bottom")
    axes[2, 1].text(measured_phase.real, measured_phase.imag, " measured", va="top")
    axes[2, 1].set_aspect("equal", adjustable="box")
    axes[2, 1].set_xlim(-1.1, 1.1)
    axes[2, 1].set_ylim(-1.1, 1.1)
    axes[2, 1].set_title("(f) Complex peak phase in the I/Q plane")
    axes[2, 1].set_xlabel("I")
    axes[2, 1].set_ylabel("Q")
    axes[2, 1].grid(alpha=0.3)

    backend = plt.get_backend().lower()
    if backend not in {"agg", "pdf", "ps", "svg"}:
        plt.show()


if __name__ == "__main__":
    main()
