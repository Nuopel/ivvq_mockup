"""Transmit-signal primitives for the IVVQ sonar package."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np

WindowName = Literal["rectangular", "hann"]
ChirpKind = Literal["complex_baseband", "complex_passband", "real_passband"]


@dataclass(frozen=True)
class SignalParameters:
    """Physical and sampling parameters for a sonar transmit signal."""

    sound_speed: float
    sample_rate: float
    carrier_frequency: float
    bandwidth: float
    duration: float

    def __post_init__(self) -> None:
        for name in ("sound_speed", "sample_rate", "carrier_frequency", "bandwidth", "duration"):
            if getattr(self, name) <= 0:
                raise ValueError(f"{name} must be strictly positive.")

    @property
    def wavelength(self) -> float:
        """Acoustic wavelength at the carrier frequency, in meters."""
        return self.sound_speed / self.carrier_frequency

    @property
    def n_samples(self) -> int:
        """Number of samples in the pulse."""
        return int(round(self.duration * self.sample_rate))

    @property
    def range_resolution(self) -> float:
        """Theoretical pulse-compression range resolution, in meters."""
        return self.sound_speed / (2.0 * self.bandwidth)

    @property
    def processing_gain_db(self) -> float:
        """Ideal time-bandwidth processing gain, in dB."""
        return 10.0 * np.log10(self.bandwidth * self.duration)


@dataclass(frozen=True)
class LfmChirp:
    """Generated linear frequency-modulated chirp."""

    time: np.ndarray
    samples: np.ndarray
    parameters: SignalParameters
    window: WindowName = "rectangular"
    baseband: bool = True
    kind: ChirpKind = "complex_baseband"


def window_values(name: WindowName, n_samples: int) -> np.ndarray:
    """Return the transmit-pulse window coefficients."""
    if n_samples < 0:
        raise ValueError("n_samples must be non-negative.")
    if name == "rectangular":
        return np.ones(n_samples, dtype=float)
    if name == "hann":
        return np.hanning(n_samples)
    raise ValueError(f"Unsupported window: {name!r}.")


def generate_lfm_chirp(
    parameters: SignalParameters,
    *,
    window: WindowName = "rectangular",
    baseband: bool = True,
) -> LfmChirp:
    """Generate a complex analytic LFM chirp."""
    n_samples = parameters.n_samples
    if n_samples < 2:
        raise ValueError("The chirp duration and sample rate must produce at least two samples.")

    if not baseband:
        highest_frequency = parameters.carrier_frequency + 0.5 * parameters.bandwidth
        if highest_frequency >= 0.5 * parameters.sample_rate:
            raise ValueError("The passband chirp exceeds the Nyquist frequency.")

    time = np.arange(n_samples, dtype=float) / parameters.sample_rate
    slope = parameters.bandwidth / parameters.duration
    start_frequency = -0.5 * parameters.bandwidth
    if not baseband:
        start_frequency += parameters.carrier_frequency

    phase = 2.0 * np.pi * (start_frequency * time + 0.5 * slope * time**2)
    samples = np.exp(1j * phase) * window_values(window, n_samples)
    kind: ChirpKind = "complex_baseband" if baseband else "complex_passband"
    return LfmChirp(
        time=time,
        samples=samples.astype(complex),
        parameters=parameters,
        window=window,
        baseband=baseband,
        kind=kind,
    )


def generate_real_lfm_chirp(
    parameters: SignalParameters,
    *,
    window: WindowName = "rectangular",
) -> LfmChirp:
    """Generate the real passband LFM chirp that a transducer can emit."""
    n_samples = parameters.n_samples
    if n_samples < 2:
        raise ValueError("The chirp duration and sample rate must produce at least two samples.")

    highest_frequency = parameters.carrier_frequency + 0.5 * parameters.bandwidth
    if highest_frequency >= 0.5 * parameters.sample_rate:
        raise ValueError("The real passband chirp exceeds the Nyquist frequency.")

    time = np.arange(n_samples, dtype=float) / parameters.sample_rate
    slope = parameters.bandwidth / parameters.duration
    start_frequency = parameters.carrier_frequency - 0.5 * parameters.bandwidth
    phase = 2.0 * np.pi * (start_frequency * time + 0.5 * slope * time**2)
    samples = np.cos(phase) * window_values(window, n_samples)
    return LfmChirp(
        time=time,
        samples=samples,
        parameters=parameters,
        window=window,
        baseband=False,
        kind="real_passband",
    )


def _lowpass_fft(signal: np.ndarray, *, sample_rate: float, cutoff_hz: float) -> np.ndarray:
    """Keep only frequency bins inside +/- cutoff_hz."""
    signal = np.asarray(signal)
    if signal.ndim != 1:
        raise ValueError("signal must be one-dimensional.")
    if signal.size == 0:
        raise ValueError("signal must not be empty.")
    if sample_rate <= 0:
        raise ValueError("sample_rate must be strictly positive.")
    if cutoff_hz <= 0:
        raise ValueError("cutoff_hz must be strictly positive.")

    spectrum = np.fft.fft(signal)
    frequencies = np.fft.fftfreq(signal.size, d=1.0 / sample_rate)
    spectrum[np.abs(frequencies) > cutoff_hz] = 0.0
    return np.fft.ifft(spectrum)


def demodulate_to_complex_baseband(
    real_signal: np.ndarray,
    *,
    sample_rate: float,
    carrier_frequency: float,
    lowpass_cutoff_hz: float,
) -> np.ndarray:
    """Convert a real passband signal into complex I/Q baseband.

    The conversion follows the textbook receiver bridge:
    mix by ``exp(-j 2 pi fc t)`` and remove the image term with an ideal
    low-pass filter. The factor 2 restores the envelope amplitude.
    """
    signal = np.asarray(real_signal)
    if signal.ndim != 1:
        raise ValueError("real_signal must be one-dimensional.")
    if signal.size == 0:
        raise ValueError("real_signal must not be empty.")
    if np.iscomplexobj(signal):
        raise ValueError("real_signal must be real-valued.")
    if sample_rate <= 0:
        raise ValueError("sample_rate must be strictly positive.")
    if carrier_frequency <= 0:
        raise ValueError("carrier_frequency must be strictly positive.")

    time = np.arange(signal.size, dtype=float) / sample_rate
    mixed = signal.astype(float, copy=False) * np.exp(-1j * 2.0 * np.pi * carrier_frequency * time)
    return 2.0 * _lowpass_fft(mixed, sample_rate=sample_rate, cutoff_hz=lowpass_cutoff_hz)
