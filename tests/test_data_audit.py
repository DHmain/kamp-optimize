"""원본 감사의 재현 가능한 산식 판정을 검증한다."""

from __future__ import annotations

import csv
import sys
from datetime import datetime, timedelta
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from services.data import DailyRecord, REQUIRED_COLUMNS, audit_raw_csv
from services.experiment import _daily_features, make_expanding_folds, render_feature_availability, write_experiment_plan


def test_audit_recognizes_personnel_ratio_with_csv_precision(tmp_path: Path) -> None:
    raw_path = tmp_path / "sample.csv"
    row = {
        "날짜": "20210107",
        "시간": "7",
        "15분": "50",
        "30분": "50",
        "45분": "50",
        "60분": "75",
        "평균": "56.25",
        "생산량": "2841",
        "기온": "0",
        "풍속": "0",
        "습도": "0",
        "강수량": "0",
        "전기요금(계절)": "109.8",
        "day": "4",
        "d": "7",
        "m": "1",
        "공장인원": "12.62666667",
        "인건비": "0",
    }
    with raw_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerow(row)

    audit = audit_raw_csv(raw_path)

    assert audit["personnel_nonmissing_count"] == 1
    assert audit["personnel_formula_match_count"] == 1


def test_s0_features_exclude_target_day_production_and_s1_adds_it() -> None:
    records = [
        DailyRecord(
            date=datetime(2021, 1, 1) + timedelta(days=index),
            slot_values=tuple(float(index) for _ in range(96)),
            production=float(index * 100),
            price=109.8,
            weekday=index % 7,
            day=index + 1,
            month=1,
            labor_cost=10.0,
            personnel_by_hour=tuple(999.0 for _ in range(24)),
        )
        for index in range(15)
    ]

    s0 = _daily_features(records, 14, "S0")
    s1 = _daily_features(records, 14, "S1")

    assert len(s0) == 9
    assert s1[:-1] == s0
    assert s1[-1] == records[14].production
    assert 999.0 not in s0
    assert "공장인원" in render_feature_availability()
    assert "누수 차단" in render_feature_availability()


def test_expanding_folds_cover_all_post_training_days_and_write_manifest(tmp_path: Path) -> None:
    records = [
        DailyRecord(
            date=datetime(2021, 1, 1) + timedelta(days=index),
            slot_values=tuple(float(index) for _ in range(96)),
            production=float(index),
            price=109.8,
            weekday=index % 7,
            day=(index % 28) + 1,
            month=1,
            labor_cost=10.0,
            personnel_by_hour=tuple(0.0 for _ in range(24)),
        )
        for index in range(255)
    ]
    folds = make_expanding_folds(records)

    assert len(folds) == 4
    assert folds[0][0] == list(range(120))
    assert [index for _, valid in folds for index in valid] == list(range(120, 255))
    assert all(train[-1] < valid[0] for train, valid in folds)

    write_experiment_plan(
        records,
        {
            "canonical_day_count": 255,
            "excluded_invalid_dates": ["20210713", "20210715"],
            "excluded_invalid_day_count": 2,
            "excluded_invalid_row_count": 48,
        },
        tmp_path,
    )

    manifest = (tmp_path / "artifacts" / "configs" / "fold_manifest.json").read_text(encoding="utf-8")
    design = (tmp_path / "reports" / "experiment_design.md").read_text(encoding="utf-8")
    assert '"splitter": "expanding-window"' in manifest
    assert '"excluded_invalid_row_count": 48' in manifest
    assert "255일" in design
