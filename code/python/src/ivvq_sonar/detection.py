"""Range estimation and detection helpers for the IVVQ sonar package."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from ivvq_sonar.processing import RangeCompression


@dataclass(frozen=True)
class RangeDetection:
    """Strongest range-profile detection result."""

    detected: bool
    peak_index: int | None
    delay: float | None
    range_m: float | None
    peak_magnitude: float
    threshold: float | None = None

    def range_error(self, true_range_m: float) -> float | None:
        """Estimated range minus ground-truth range, in meters."""
        if self.range_m is None:
            return None
        return self.range_m - true_range_m


def detect_strongest_peak(
    compressed: RangeCompression,
    *,
    threshold: float | None = None,
) -> RangeDetection:
    """Detect the strongest peak in a range-compressed profile."""
    magnitude = compressed.magnitude
    if magnitude.ndim != 1 or magnitude.size == 0:
        raise ValueError("compressed magnitude must be a non-empty one-dimensional array.")
    if threshold is not None and threshold < 0:
        raise ValueError("threshold must be non-negative.")

    peak_index = int(np.argmax(magnitude))
    peak_magnitude = float(magnitude[peak_index])
    detected = threshold is None or peak_magnitude >= threshold

    if not detected:
        return RangeDetection(
            detected=False,
            peak_index=None,
            delay=None,
            range_m=None,
            peak_magnitude=peak_magnitude,
            threshold=threshold,
        )

    return RangeDetection(
        detected=True,
        peak_index=peak_index,
        delay=float(compressed.delay[peak_index]),
        range_m=float(compressed.range_axis[peak_index]),
        peak_magnitude=peak_magnitude,
        threshold=threshold,
    )
