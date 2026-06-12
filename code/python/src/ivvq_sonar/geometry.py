"""Free-field geometry helpers for the IVVQ sonar package."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np


@dataclass(frozen=True)
class Position:
    """3D point in the sonar world frame, in meters."""

    x: float
    y: float
    z: float

    def as_array(self) -> np.ndarray:
        """Return coordinates as a float array with shape ``(3,)``."""
        return np.array([self.x, self.y, self.z], dtype=float)


@dataclass(frozen=True)
class PointTarget:
    """Ideal point scatterer used by the free-field echo model."""

    position: Position
    reflectivity: complex = 1.0 + 0.0j
    label: str | None = None


def _as_position_array(point: Position | PointTarget | Iterable[float]) -> np.ndarray:
    if isinstance(point, PointTarget):
        return point.position.as_array()
    if isinstance(point, Position):
        return point.as_array()

    array = np.asarray(point, dtype=float)
    if array.shape != (3,):
        raise ValueError("Position-like inputs must have shape (3,).")
    return array


def distance(a: Position | PointTarget | Iterable[float], b: Position | PointTarget | Iterable[float]) -> float:
    """Euclidean distance between two 3D position-like objects, in meters."""
    return float(np.linalg.norm(_as_position_array(b) - _as_position_array(a)))


def one_way_range(
    sonar_position: Position | Iterable[float],
    target: Position | PointTarget | Iterable[float],
) -> float:
    """One-way propagation range from sonar to target, in meters."""
    return distance(sonar_position, target)


def ranges_to_targets(
    sonar_position: Position | Iterable[float],
    targets: Iterable[Position | PointTarget | Iterable[float]],
) -> np.ndarray:
    """One-way ranges from one sonar position to multiple targets."""
    return np.array([one_way_range(sonar_position, target) for target in targets], dtype=float)


def two_way_delay_from_range(range_m: float | np.ndarray, sound_speed: float) -> float | np.ndarray:
    """Two-way travel delay for a monostatic sonar path."""
    if sound_speed <= 0:
        raise ValueError("sound_speed must be strictly positive.")
    return 2.0 * np.asarray(range_m, dtype=float) / sound_speed


def two_way_delay(
    sonar_position: Position | Iterable[float],
    target: Position | PointTarget | Iterable[float],
    sound_speed: float,
) -> float:
    """Two-way delay between a monostatic sonar and one target, in seconds."""
    return float(two_way_delay_from_range(one_way_range(sonar_position, target), sound_speed))


def two_way_delays(
    sonar_position: Position | Iterable[float],
    targets: Iterable[Position | PointTarget | Iterable[float]],
    sound_speed: float,
) -> np.ndarray:
    """Two-way delays between a monostatic sonar and multiple targets."""
    return np.asarray(two_way_delay_from_range(ranges_to_targets(sonar_position, targets), sound_speed), dtype=float)
