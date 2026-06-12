"""Free-field echo synthesis for the IVVQ sonar package."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Literal

import numpy as np

from ivvq_sonar.geometry import PointTarget, Position, one_way_range, two_way_delay
from ivvq_sonar.signals import LfmChirp

SpreadingModel = Literal["none", "inverse_square"]


@dataclass(frozen=True)
class EchoSimulation:
    """Time-domain received signal and target-level propagation metadata."""

    time: np.ndarray
    samples: np.ndarray
    ranges: np.ndarray
    delays: np.ndarray
    amplitudes: np.ndarray
    delay_samples: np.ndarray


def spreading_amplitude(range_m: float | np.ndarray, model: SpreadingModel = "inverse_square") -> float | np.ndarray:
    """Return the free-field amplitude factor for a one-way target range."""
    range_array = np.asarray(range_m, dtype=float)
    if np.any(range_array < 0):
        raise ValueError("range_m must be non-negative.")

    if model == "none":
        return np.ones_like(range_array, dtype=float)
    if model == "inverse_square":
        return 1.0 / np.maximum(range_array, np.finfo(float).eps) ** 2
    raise ValueError(f"Unsupported spreading model: {model!r}.")


def simulate_free_field_echoes(
    chirp: LfmChirp,
    sonar_position: Position | Iterable[float],
    targets: Iterable[PointTarget],
    *,
    receive_duration: float | None = None,
    spreading_model: SpreadingModel = "inverse_square",
    noise_std: float = 0.0,
    rng: np.random.Generator | None = None,
) -> EchoSimulation:
    """Simulate delayed point-target echoes for a monostatic free-field sonar.

    Delays are placed on the nearest sample for WBS1/WBS3 simplicity. Real
    passband chirps produce real hydrophone-like echoes. Complex chirps produce
    complex analytic/baseband echoes with the two-way phase term
    ``exp(-j 2 k R)``.
    """
    targets = list(targets)
    if not targets:
        raise ValueError("At least one target is required.")
    if noise_std < 0:
        raise ValueError("noise_std must be non-negative.")

    sample_rate = chirp.parameters.sample_rate
    ranges = np.array([one_way_range(sonar_position, target) for target in targets], dtype=float)
    delays = np.array(
        [two_way_delay(sonar_position, target, chirp.parameters.sound_speed) for target in targets],
        dtype=float,
    )
    delay_samples = np.rint(delays * sample_rate).astype(int)
    if np.any(delay_samples < 0):
        raise ValueError("Target delays must be non-negative.")

    if receive_duration is None:
        n_receive = int(delay_samples.max() + chirp.samples.size)
    else:
        if receive_duration <= 0:
            raise ValueError("receive_duration must be strictly positive.")
        n_receive = int(round(receive_duration * sample_rate))
        if n_receive < 1:
            raise ValueError("receive_duration is too short for the sample rate.")

    is_real_physical_signal = chirp.kind == "real_passband"
    samples = np.zeros(n_receive, dtype=float if is_real_physical_signal else complex)
    wavenumber = 2.0 * np.pi / chirp.parameters.wavelength
    amplitudes = np.empty(len(targets), dtype=float if is_real_physical_signal else complex)

    for index, target in enumerate(targets):
        start = delay_samples[index]
        stop = min(start + chirp.samples.size, n_receive)
        if start >= n_receive or stop <= start:
            amplitudes[index] = 0.0
            continue

        amplitude = target.reflectivity * spreading_amplitude(ranges[index], spreading_model)
        if is_real_physical_signal:
            amplitude = float(np.real(amplitude))
        else:
            amplitude *= np.exp(-1j * 2.0 * wavenumber * ranges[index])
        amplitudes[index] = amplitude
        samples[start:stop] += amplitude * chirp.samples[: stop - start]

    if noise_std > 0:
        generator = rng if rng is not None else np.random.default_rng()
        if is_real_physical_signal:
            noise = generator.normal(scale=noise_std, size=n_receive)
        else:
            noise = generator.normal(scale=noise_std, size=n_receive) + 1j * generator.normal(scale=noise_std, size=n_receive)
        samples = samples + noise

    time = np.arange(n_receive, dtype=float) / sample_rate
    return EchoSimulation(
        time=time,
        samples=samples,
        ranges=ranges,
        delays=delays,
        amplitudes=amplitudes,
        delay_samples=delay_samples,
    )
