import numpy as np
import pytest

from ivvq_sonar import (
    PointTarget,
    Position,
    SignalParameters,
    generate_lfm_chirp,
    generate_real_lfm_chirp,
    simulate_free_field_echoes,
    spreading_amplitude,
)


def _reference_complex_chirp():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=100_000.0,
        carrier_frequency=25_000.0,
        bandwidth=10_000.0,
        duration=0.01,
    )
    return generate_lfm_chirp(params)


def _reference_real_chirp():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=100_000.0,
        carrier_frequency=25_000.0,
        bandwidth=10_000.0,
        duration=0.01,
    )
    return generate_real_lfm_chirp(params)


def test_spreading_amplitude_supports_none_and_inverse_square():
    assert spreading_amplitude(10.0, model="none") == pytest.approx(1.0)
    assert spreading_amplitude(10.0, model="inverse_square") == pytest.approx(1.0 / 100.0)


def test_spreading_amplitude_rejects_negative_range():
    with pytest.raises(ValueError, match="non-negative"):
        spreading_amplitude(-1.0)


def test_simulate_free_field_echoes_places_a_single_target_at_expected_delay():
    chirp = _reference_real_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 15.0), reflectivity=1.0)

    echo = simulate_free_field_echoes(chirp, sonar, [target], spreading_model="none")

    assert echo.delay_samples.tolist() == [2000]
    assert echo.delays[0] == pytest.approx(0.02)
    assert echo.ranges[0] == pytest.approx(15.0)
    assert echo.samples.dtype == np.float64
    np.testing.assert_allclose(echo.samples[2000:2000 + chirp.samples.size], chirp.samples)


def test_simulate_free_field_echoes_applies_complex_phase_for_analytic_chirp():
    chirp = _reference_complex_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 15.0), reflectivity=1.0)

    echo = simulate_free_field_echoes(chirp, sonar, [target], spreading_model="none")

    assert echo.samples.dtype == np.complex128
    expected_phase = np.exp(-1j * 2.0 * (2.0 * np.pi / chirp.parameters.wavelength) * 15.0)
    np.testing.assert_allclose(echo.amplitudes[0], expected_phase)
    np.testing.assert_allclose(echo.samples[2000:2000 + chirp.samples.size], expected_phase * chirp.samples)


def test_simulate_free_field_echoes_adds_deterministic_noise_when_rng_is_seeded():
    chirp = _reference_real_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 15.0), reflectivity=1.0)

    echo_a = simulate_free_field_echoes(
        chirp,
        sonar,
        [target],
        spreading_model="none",
        noise_std=1e-3,
        rng=np.random.default_rng(1234),
    )
    echo_b = simulate_free_field_echoes(
        chirp,
        sonar,
        [target],
        spreading_model="none",
        noise_std=1e-3,
        rng=np.random.default_rng(1234),
    )

    np.testing.assert_allclose(echo_a.samples, echo_b.samples)


def test_simulate_free_field_echoes_rejects_invalid_inputs():
    chirp = _reference_real_chirp()
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(0.0, 0.0, 15.0), reflectivity=1.0)

    with pytest.raises(ValueError, match="At least one target"):
        simulate_free_field_echoes(chirp, sonar, [], spreading_model="none")

    with pytest.raises(ValueError, match="noise_std"):
        simulate_free_field_echoes(chirp, sonar, [target], noise_std=-1.0)
