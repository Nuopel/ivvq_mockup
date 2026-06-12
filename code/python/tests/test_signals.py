import numpy as np
import pytest

from ivvq_sonar import (
    LfmChirp,
    SignalParameters,
    demodulate_to_complex_baseband,
    generate_lfm_chirp,
    generate_real_lfm_chirp,
    window_values,
)


def test_signal_parameters_compute_reference_quantities():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=100_000.0,
        carrier_frequency=25_000.0,
        bandwidth=10_000.0,
        duration=0.01,
    )

    assert params.wavelength == pytest.approx(1500.0 / 25_000.0)
    assert params.n_samples == 1000
    assert params.range_resolution == pytest.approx(1500.0 / (2.0 * 10_000.0))
    assert params.processing_gain_db == pytest.approx(10.0 * np.log10(10_000.0 * 0.01))


def test_signal_parameters_reject_non_positive_values():
    with pytest.raises(ValueError, match="sample_rate"):
        SignalParameters(
            sound_speed=1500.0,
            sample_rate=0.0,
            carrier_frequency=25_000.0,
            bandwidth=10_000.0,
            duration=0.01,
        )


def test_window_values_supports_rectangular_and_hann():
    rectangular = window_values("rectangular", 5)
    hann = window_values("hann", 5)

    assert np.allclose(rectangular, np.ones(5))
    assert hann.shape == (5,)
    assert hann[0] == pytest.approx(0.0)
    assert hann[-1] == pytest.approx(0.0)


def test_window_values_rejects_unknown_window():
    with pytest.raises(ValueError, match="Unsupported window"):
        window_values("triangular", 8)  # type: ignore[arg-type]


def test_normalize_signal_rejects_non_1d_arrays():
    from ivvq_sonar import normalize_signal

    with pytest.raises(ValueError, match="1-D"):
        normalize_signal(np.zeros((2, 2)))


def test_lfm_chirp_has_expected_length_and_unit_rectangular_amplitude():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=100_000.0,
        carrier_frequency=25_000.0,
        bandwidth=10_000.0,
        duration=0.01,
    )

    chirp = generate_lfm_chirp(params)

    assert isinstance(chirp, LfmChirp)
    assert chirp.time.shape == (1000,)
    assert chirp.samples.shape == (1000,)
    np.testing.assert_allclose(np.abs(chirp.samples), 1.0)


def test_baseband_lfm_chirp_sweeps_across_requested_bandwidth():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=200_000.0,
        carrier_frequency=30_000.0,
        bandwidth=20_000.0,
        duration=0.02,
    )

    chirp = generate_lfm_chirp(params)
    phase = np.unwrap(np.angle(chirp.samples))
    instantaneous_frequency = np.diff(phase) / (2.0 * np.pi) * params.sample_rate

    assert instantaneous_frequency[0] == pytest.approx(-0.5 * params.bandwidth, rel=0.02)
    assert instantaneous_frequency[-1] == pytest.approx(0.5 * params.bandwidth, rel=0.02)


def test_hann_window_tapers_chirp_edges():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=100_000.0,
        carrier_frequency=25_000.0,
        bandwidth=10_000.0,
        duration=0.01,
    )

    chirp = generate_lfm_chirp(params, window="hann")

    assert abs(chirp.samples[0]) == pytest.approx(0.0)
    assert abs(chirp.samples[-1]) == pytest.approx(0.0)
    assert np.max(np.abs(chirp.samples)) > 0.99


def test_passband_chirp_checks_nyquist_limit():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=60_000.0,
        carrier_frequency=28_000.0,
        bandwidth=10_000.0,
        duration=0.01,
    )

    with pytest.raises(ValueError, match="Nyquist"):
        generate_lfm_chirp(params, baseband=False)


def test_real_lfm_chirp_is_real_passband_signal():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=200_000.0,
        carrier_frequency=30_000.0,
        bandwidth=20_000.0,
        duration=0.01,
    )

    chirp = generate_real_lfm_chirp(params, window="hann")

    assert chirp.kind == "real_passband"
    assert chirp.baseband is False
    assert np.isrealobj(chirp.samples)
    assert chirp.samples.shape == (params.n_samples,)
    assert abs(chirp.samples[0]) == pytest.approx(0.0)


def test_demodulate_to_complex_baseband_recovers_the_reference_chirp_shape():
    params = SignalParameters(
        sound_speed=1500.0,
        sample_rate=200_000.0,
        carrier_frequency=30_000.0,
        bandwidth=20_000.0,
        duration=0.01,
    )

    real_chirp = generate_real_lfm_chirp(params, window="hann")
    iq_chirp = demodulate_to_complex_baseband(
        real_chirp.samples,
        sample_rate=params.sample_rate,
        carrier_frequency=params.carrier_frequency,
        lowpass_cutoff_hz=0.65 * params.bandwidth,
    )
    reference_chirp = generate_lfm_chirp(params, window="hann")

    assert np.iscomplexobj(iq_chirp)
    assert iq_chirp.shape == real_chirp.samples.shape
    np.testing.assert_allclose(iq_chirp[50:-50], reference_chirp.samples[50:-50], atol=5e-2, rtol=5e-2)
