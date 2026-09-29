"""15분 롤링 시계열 AI 실험의 실행 계약.

LSTM/GRU 학습 구현은 이 모듈의 설정과 sequence_data의 window 계약을 따른다.
기존 day-ahead 회귀와 다른 예측 시점이므로 결과를 합산하거나 직접 비교하지 않는다.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TimeSeriesExperimentConfig:
    experiment_name: str = "time_series_15m"
    input_steps: int = 96
    horizon_steps: int = 1
    stride_steps: int = 1
    splitter: str = "expanding-window"
    seed: int = 20260929
    allowed_features: tuple[str, ...] = ("past_load", "calendar", "tariff")
    excluded_features: tuple[str, ...] = ("personnel", "future_load", "unverified_production", "observed_weather")


DEFAULT_CONFIG = TimeSeriesExperimentConfig()
