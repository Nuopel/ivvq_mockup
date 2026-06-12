import numpy as np
import pytest

from ivvq_sonar import (
    PointTarget,
    Position,
    RangeCompression,
    SignalParameters,
    detect_strongest_peak,
    generate_real_lfm_chirp,
    matched_filter,
    range_compress,
    simulate_free_field_echoes,
)


def _reference_chirp():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=200_000.0,
        carrier_frequency=30_000.0,
        bandwidth=20_000.0,
        duration=0.004,
    )
    return generate_real_lfm_chirp(params, window="hann")


def test_matched_filter_rejects_invalid_inputs():
    with pytest.raises(ValueError, match="one-dimensional"):
        matched_filter(np.zeros((2, 2)), np.ones(4))

    with pytest.raises(ValueError, match="must not be empty"):
        matched_filter(np.array([]), np.ones(4))


def test_range_compression_single_target_peak_matches_true_range():
    chirp = _reference_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 20.0), reflectivity=1.0)
    echo = simulate_free_field_echoes(chirp, sonar, [target], spreading_model="none")

    compressed = range_compress(echo.samples, chirp)
    peak_index = np.argmax(compressed.magnitude)

    assert compressed.range_axis[peak_index] == pytest.approx(
        20.0, abs=chirp.parameters.sound_speed / chirp.parameters.sample_rate
    )
    assert compressed.magnitude[peak_index] == pytest.approx(1.0)


def test_range_compression_two_targets_has_responses_near_both_ranges():
    chirp = _reference_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    targets = [
        PointTarget(Position(0.0, 0.0, 18.0), reflectivity=1.0),
        PointTarget(Position(0.0, 0.0, 32.0), reflectivity=0.7),
    ]
    echo = simulate_free_field_echoes(chirp, sonar, targets, spreading_model="none")

    compressed = range_compress(echo.samples, chirp)
    first_window = np.abs(compressed.range_axis - 18.0) < 0.1
    second_window = np.abs(compressed.range_axis - 32.0) < 0.1

    assert np.max(compressed.magnitude[first_window]) > 0.9
    assert np.max(compressed.magnitude[second_window]) > 0.5


def test_range_compression_can_preserve_absolute_scale():
    chirp = _reference_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 20.0), reflectivity=1.0)
    echo = simulate_free_field_echoes(chirp, sonar, [target], spreading_model="none")

    compressed = range_compress(echo.samples, chirp, normalize=False)

    assert np.max(compressed.magnitude) > 1.0


def test_range_compression_rejects_empty_profile():
    chirp = _reference_chirp()

    compressed = RangeCompression(delay=np.array([]), range_axis=np.array([]), samples=np.array([]))

    with pytest.raises(ValueError, match="non-empty"):
        detect_strongest_peak(compressed)


def test_detect_strongest_peak_estimates_range_and_delay():
    chirp = _reference_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 20.0), reflectivity=1.0)
    echo = simulate_free_field_echoes(chirp, sonar, [target], spreading_model="none")

    compressed = range_compress(echo.samples, chirp)
    detection = detect_strongest_peak(compressed, threshold=0.5)

    assert detection.detected
    assert detection.range_m == pytest.approx(20.0, abs=chirp.parameters.sound_speed / chirp.parameters.sample_rate)
    assert detection.delay == pytest.approx(2.0 * 20.0 / chirp.parameters.sound_speed, abs=1.0 / chirp.parameters.sample_rate)
    assert detection.range_error(20.0) == pytest.approx(0.0, abs=chirp.parameters.sound_speed / chirp.parameters.sample_rate)


def test_detect_strongest_peak_handles_threshold_and_noise():
    chirp = _reference_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 20.0), reflectivity=1.0)
    echo = simulate_free_field_echoes(
        chirp,
        sonar,
        [target],
        spreading_model="none",
        noise_std=0.05,
        rng=np.random.default_rng(2026),
    )

    compressed = range_compress(echo.samples, chirp)
    detection = detect_strongest_peak(compressed, threshold=0.4)

    assert detection.detected
    assert detection.range_m == pytest.approx(20.0, abs=2.0 * chirp.parameters.sound_speed / chirp.parameters.sample_rate)
