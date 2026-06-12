"""Small signal-processing helpers for the IVVQ sonar package."""

from __future__ import annotations

import numpy as np


def normalize_signal(x: np.ndarray) -> np.ndarray:
    """Normalize a signal by its maximum absolute value.

    Parameters
    ----------
    x:
        Input 1-D array.

    Returns
    -------
    np.ndarray
        Normalized array with max(abs(y)) == 1 when x is non-zero.
    """
    x = np.asarray(x)
    if x.ndim != 1:
        raise ValueError("normalize_signal expects a 1-D array")

    scale = np.max(np.abs(x))
    if scale == 0.0:
        return x.copy()
    return x / scale
