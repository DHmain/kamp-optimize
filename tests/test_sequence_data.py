import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from services.sequence_data import QuarterHourObservation, build_contiguous_windows


def _observations(count: int) -> list[QuarterHourObservation]:
    start = datetime(2021, 1, 1)
    return [QuarterHourObservation(start + timedelta(minutes=15 * index), float(index)) for index in range(count)]


def test_windows_use_only_past_inputs_and_expected_horizon() -> None:
    windows = build_contiguous_windows(_observations(8), input_steps=4, horizon_steps=2, stride_steps=2)

    assert len(windows) == 2
    assert windows[0].inputs == (0.0, 1.0, 2.0, 3.0)
    assert windows[0].targets == (4.0, 5.0)
    assert windows[0].target_start - windows[0].input_start == timedelta(minutes=60)


def test_windows_never_cross_a_missing_quarter_hour() -> None:
    observations = _observations(8)
    observations[4] = QuarterHourObservation(observations[4].timestamp + timedelta(minutes=15), observations[4].load)

    assert build_contiguous_windows(observations, input_steps=4, horizon_steps=1) == []


def test_window_parameters_must_be_positive() -> None:
    with pytest.raises(ValueError):
        build_contiguous_windows(_observations(3), input_steps=0, horizon_steps=1)
