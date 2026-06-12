"""WBS3.4 example: LFM chirp generation.

This example shows the minimal transmit pulse used by the IVVQ sonar
reference chain.

Aim
----
Generate a reference LFM chirp in both complex baseband and real passband
form, then inspect the key derived quantities:
- pulse length
- wavelength
- range resolution
- processing gain

Steps
-----
1. Define the physical and sampling parameters.
2. Generate the rectangular and Hann-windowed chirps.
3. Print the derived quantities and basic checks.
4. Plot the time-domain waveforms and amplitude windows if Matplotlib is
   available.

Analysis
--------
- The real passband chirp is the physical transmitted signal.
- The complex baseband chirp is the analytic version used for coherent
  processing.
- The Hann window tapers the edges to zero and reduces sidelobes.
- The sweep should cover the requested bandwidth and stay within Nyquist.
"""

from __future__ import annotations

import os
import tempfile

import numpy as np

from ivvq_sonar import SignalParameters, generate_lfm_chirp, generate_real_lfm_chirp
import matplotlib.pyplot as plt

if __name__ == "__main__":
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=200_000.0,
        carrier_frequency=30_000.0,
        bandwidth=20_000.0,
        duration=0.02,
    )

    real_rectangular = generate_real_lfm_chirp(params, window="rectangular")
    real_hann = generate_real_lfm_chirp(params, window="hann")
    complex_baseband = generate_lfm_chirp(params, window="rectangular", baseband=True)

    print("WBS3.4 - LFM chirp generation")
    print(f"sample rate:       {params.sample_rate:.1f} Hz")
    print(f"carrier frequency: {params.carrier_frequency:.1f} Hz")
    print(f"bandwidth:         {params.bandwidth:.1f} Hz")
    print(f"duration:          {params.duration:.4f} s")
    print(f"samples:           {params.n_samples}")
    print(f"wavelength:        {params.wavelength:.4f} m")
    print(f"range resolution:  {params.range_resolution:.4f} m")
    print(f"processing gain:   {params.processing_gain_db:.2f} dB")
    print(f"rectangular edge amplitude: {abs(real_rectangular.samples[0]):.3f}")
    print(f"hann edge amplitude:        {abs(real_hann.samples[0]):.3f}")
    print(f"hann peak amplitude:        {np.max(np.abs(real_hann.samples)):.3f}")
    print(f"baseband sample dtype:      {complex_baseband.samples.dtype}")

    mpl_config_dir = os.path.join(tempfile.gettempdir(), "matplotlib")
    os.makedirs(mpl_config_dir, exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", mpl_config_dir)



    time_ms = real_rectangular.time * 1e3
    rectangular_window = np.ones_like(real_rectangular.samples)
    hann_window = np.hanning(real_hann.samples.size)

    figure, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=False)
    figure.suptitle("WBS3.4 - LFM Chirp Generation")

    axes[0].plot(time_ms, real_rectangular.samples, label="real passband")
    axes[0].plot(time_ms, complex_baseband.samples.real, label="baseband I", alpha=0.8)
    axes[0].set_title("Transmit waveforms")
    axes[0].set_xlabel("time [ms]")
    axes[0].set_ylabel("amplitude")
    axes[0].grid(alpha=0.3)
    axes[0].legend(loc="upper right")

    axes[1].plot(time_ms, rectangular_window, label="rectangular")
    axes[1].plot(time_ms, hann_window, label="Hann", alpha=0.85)
    axes[1].set_title("Transmit pulse window")
    axes[1].set_xlabel("time [ms]")
    axes[1].set_ylabel("amplitude")
    axes[1].grid(alpha=0.3)
    axes[1].legend(loc="upper right")

    frequency_axis = np.fft.fftshift(
        np.fft.fftfreq(real_rectangular.samples.size, d=1.0 / real_rectangular.parameters.sample_rate)
    )
    rectangular_spectrum = np.fft.fftshift(np.fft.fft(real_rectangular.samples))
    hann_spectrum = np.fft.fftshift(np.fft.fft(real_hann.samples))
    rectangular_spectrum_db = 20.0 * np.log10(
        np.maximum(np.abs(rectangular_spectrum), 1e-12) / np.max(np.abs(rectangular_spectrum))
    )
    hann_spectrum_db = 20.0 * np.log10(np.maximum(np.abs(hann_spectrum), 1e-12) / np.max(np.abs(hann_spectrum)))

    axes[2].plot(frequency_axis / 1e3, rectangular_spectrum_db, label="rectangular")
    axes[2].plot(frequency_axis / 1e3, hann_spectrum_db, label="Hann", alpha=0.85)
    axes[2].set_title("Windowed chirp spectra")
    axes[2].set_xlabel("frequency [kHz]")
    axes[2].set_ylabel("level [dB]")
    axes[2].set_ylim(-80.0, 5.0)
    axes[2].grid(alpha=0.3)
    axes[2].legend(loc="upper right")

    figure.tight_layout()

    plt.show()
