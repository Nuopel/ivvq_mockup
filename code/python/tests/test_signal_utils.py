import numpy as np

from ivvq_sonar import normalize_signal


def test_normalize_signal_sets_max_abs_to_one():
    x = np.array([0.0, 2.0, -4.0, 1.0])
    y = normalize_signal(x)

    assert np.isclose(np.max(np.abs(y)), 1.0)
    assert np.allclose(y, np.array([0.0, 0.5, -1.0, 0.25]))


def test_normalize_signal_preserves_zero_signal():
    x = np.zeros(4)
    y = normalize_signal(x)

    assert np.allclose(y, x)
