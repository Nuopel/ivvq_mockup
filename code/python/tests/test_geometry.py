import numpy as np
import pytest

from ivvq_sonar import PointTarget, Position, distance, one_way_range, ranges_to_targets, two_way_delay, two_way_delay_from_range, two_way_delays


def test_distance_and_one_way_range_use_the_same_geometry():
    sonar = Position(0.0, 0.0, 0.0)
    target = PointTarget(Position(3.0, 4.0, 12.0))

    assert distance(sonar, target) == pytest.approx(13.0)
    assert one_way_range(sonar, target) == pytest.approx(13.0)


def test_two_way_delay_from_range_matches_range_over_sound_speed():
    assert two_way_delay_from_range(30.0, sound_speed=1500.0) == pytest.approx(2.0 * 30.0 / 1500.0)


def test_two_way_delay_and_vectorized_delays():
    sonar = Position(0.0, 0.0, 0.0)
    targets = [PointTarget(Position(0.0, 0.0, 15.0)), PointTarget(Position(0.0, 0.0, 30.0))]

    assert two_way_delay(sonar, targets[0], sound_speed=1500.0) == pytest.approx(0.02)
    np.testing.assert_allclose(two_way_delays(sonar, targets, sound_speed=1500.0), [0.02, 0.04])


def test_ranges_to_targets_returns_expected_ranges():
    sonar = Position(0.0, 0.0, 0.0)
    targets = [Position(0.0, 0.0, 15.0), Position(0.0, 20.0, 0.0)]

    np.testing.assert_allclose(ranges_to_targets(sonar, targets), [15.0, 20.0])


def test_two_way_delay_rejects_non_positive_sound_speed():
    with pytest.raises(ValueError, match="sound_speed"):
        two_way_delay_from_range(10.0, sound_speed=0.0)
