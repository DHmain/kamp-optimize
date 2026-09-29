"""15분 롤링 시계열 실험용 연속 구간과 지도학습 window를 만든다."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from typing import Sequence

from services.data import DailyRecord


@dataclass(frozen=True)
class QuarterHourObservation:
    """원본 전력 한 슬롯과 그 실제 관측 시각."""

    timestamp: object
    load: float


@dataclass(frozen=True)
class SequenceWindow:
    """입력은 target 시작 전까지만 포함하는 단일 예측 window."""

    input_start: object
    target_start: object
    inputs: tuple[float, ...]
    targets: tuple[float, ...]


def flatten_quarter_hour_records(records: Sequence[DailyRecord]) -> list[QuarterHourObservation]:
    """일별 96 슬롯을 timestamp가 있는 15분 관측열로 변환한다."""

    observations: list[QuarterHourObservation] = []
    for record in records:
        for slot, load in enumerate(record.slot_values):
            observations.append(
                QuarterHourObservation(
                    timestamp=record.date + timedelta(minutes=15 * slot),
                    load=float(load),
                )
            )
    return observations


def build_contiguous_windows(
    observations: Sequence[QuarterHourObservation],
    *,
    input_steps: int,
    horizon_steps: int,
    stride_steps: int = 1,
) -> list[SequenceWindow]:
    """결측·제외 일자를 건너뛰지 않고 연속된 15분 구간에서만 window를 만든다."""

    if input_steps < 1 or horizon_steps < 1 or stride_steps < 1:
        raise ValueError("input_steps, horizon_steps, stride_steps는 모두 1 이상이어야 합니다.")

    windows: list[SequenceWindow] = []
    total = input_steps + horizon_steps
    for start in range(0, len(observations) - total + 1, stride_steps):
        chunk = observations[start:start + total]
        if any(
            later.timestamp - earlier.timestamp != timedelta(minutes=15)
            for earlier, later in zip(chunk, chunk[1:])
        ):
            continue
        windows.append(
            SequenceWindow(
                input_start=chunk[0].timestamp,
                target_start=chunk[input_steps].timestamp,
                inputs=tuple(item.load for item in chunk[:input_steps]),
                targets=tuple(item.load for item in chunk[input_steps:]),
            )
        )
    return windows
