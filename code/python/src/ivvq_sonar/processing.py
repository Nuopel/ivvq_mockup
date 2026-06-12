"""Matched filtering and range compression for the IVVQ sonar package."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ivvq_sonar.signals import LfmChirp


@dataclass(frozen=True)
class RangeCompression:
    """Matched-filter output with delay and slant-range axes."""

    delay: np.ndarray
    range_axis: np.ndarray
    samples: np.ndarray

    @property
    def magnitude(self) -> np.ndarray:
        """Absolute value of the compressed profile."""
        return np.abs(self.samples)

    @property
    def power(self) -> np.ndarray:
        """Power profile of the compressed response."""
        return self.magnitude**2


def matched_filter(received: np.ndarray, reference: np.ndarray) -> np.ndarray:
    """Correlate a received signal with a reference pulse."""
    received = np.asarray(received)
    reference = np.asarray(reference)
    if received.ndim != 1 or reference.ndim != 1:
        raise ValueError("received and reference must be one-dimensional.")
    if received.size == 0 or reference.size == 0:
        raise ValueError("received and reference must not be empty.")
    return np.correlate(received, reference, mode="full")


def range_compress(
    received: np.ndarray,
    reference_chirp: LfmChirp,
    *,
    normalize: bool = True,
) -> RangeCompression:
    """Apply matched filtering and return the physically meaningful delay side."""
    compressed_full = matched_filter(received, reference_chirp.samples)
    lags_samples = np.arange(-reference_chirp.samples.size + 1, np.asarray(received).size, dtype=int)
    positive = lags_samples >= 0
    samples = compressed_full[positive]

    if normalize:
        peak = np.max(np.abs(samples))
        if peak > 0:
            samples = samples / peak

    delay = lags_samples[positive] / reference_chirp.parameters.sample_rate
    range_axis = delay * reference_chirp.parameters.sound_speed / 2.0
    return RangeCompression(delay=delay, range_axis=range_axis, samples=samples)
