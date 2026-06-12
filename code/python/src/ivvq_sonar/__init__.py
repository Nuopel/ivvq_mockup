"""ivvq_sonar package.

Minimal package entry point for the IVVQ sonar demonstrator.
"""

from ivvq_sonar.signal_utils import normalize_signal
from ivvq_sonar.geometry import PointTarget, Position, distance, one_way_range, ranges_to_targets, two_way_delay, two_way_delay_from_range, two_way_delays
from ivvq_sonar.detection import RangeDetection, detect_strongest_peak
from ivvq_sonar.propagation import EchoSimulation, simulate_free_field_echoes, spreading_amplitude
from ivvq_sonar.processing import RangeCompression, matched_filter, range_compress
from ivvq_sonar.signals import (
    ChirpKind,
    LfmChirp,
    SignalParameters,
    WindowName,
    demodulate_to_complex_baseband,
    generate_lfm_chirp,
    generate_real_lfm_chirp,
    window_values,
)

__all__ = [
    "ChirpKind",
    "EchoSimulation",
    "LfmChirp",
    "PointTarget",
    "Position",
    "RangeCompression",
    "RangeDetection",
    "SignalParameters",
    "WindowName",
    "demodulate_to_complex_baseband",
    "distance",
    "detect_strongest_peak",
    "generate_lfm_chirp",
    "generate_real_lfm_chirp",
    "matched_filter",
    "one_way_range",
    "normalize_signal",
    "ranges_to_targets",
    "range_compress",
    "simulate_free_field_echoes",
    "spreading_amplitude",
    "two_way_delay",
    "two_way_delay_from_range",
    "two_way_delays",
    "window_values",
]
