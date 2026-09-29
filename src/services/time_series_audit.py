"""time_series_15m Phase 1의 원본 불변 감사와 연속성 계약."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path

from services.data import audit_raw_csv, build_daily_records, find_raw_csv
from services.sequence_data import build_contiguous_windows, flatten_quarter_hour_records


def audit_time_series_15m(project_root: Path, input_steps: int = 96, horizon_steps: int = 1) -> dict[str, object]:
    raw_path = find_raw_csv(project_root)
    raw = audit_raw_csv(raw_path)
    records, cleaning = build_daily_records(raw_path)
    observations = flatten_quarter_hour_records(records)
    gaps = sum(
        later.timestamp - earlier.timestamp != timedelta(minutes=15)
        for earlier, later in zip(observations, observations[1:])
    )
    total_candidates = max(0, len(observations) - input_steps - horizon_steps + 1)
    valid_windows = build_contiguous_windows(
        observations, input_steps=input_steps, horizon_steps=horizon_steps
    )
    return {
        "experiment": "time_series_15m",
        "raw_path": raw["raw_path"],
        "sha256": raw["sha256"],
        "raw_row_count": raw["row_count"],
        "raw_column_count": raw["column_count"],
        "canonical_day_count": cleaning["canonical_day_count"],
        "canonical_slot_count": len(observations),
        "excluded_invalid_dates": cleaning["excluded_invalid_dates"],
        "excluded_invalid_row_count": cleaning["excluded_invalid_row_count"],
        "continuity_gap_count": gaps,
        "input_steps": input_steps,
        "horizon_steps": horizon_steps,
        "candidate_window_count": total_candidates,
        "valid_window_count": len(valid_windows),
        "excluded_window_count": total_candidates - len(valid_windows),
    }


def render_time_series_validation(audit: dict[str, object]) -> str:
    dates = ", ".join(audit["excluded_invalid_dates"]) or "없음"
    return f"""# Time Series 15m 데이터 검증

## 확정 사실

- 원본: `{audit['raw_path']}`
- SHA-256: `{audit['sha256']}`
- 원본: {audit['raw_row_count']:,}행, {audit['raw_column_count']}열
- canonical 시계열: {audit['canonical_day_count']}일, {audit['canonical_slot_count']:,}개 15분 슬롯
- 시간 이상 제외: {dates}, {audit['excluded_invalid_row_count']}행
- 15분 연속성 단절: {audit['continuity_gap_count']}개

## 96→1 window 계약

- 입력창: 직전 {audit['input_steps']}개 슬롯
- 예측지평: 다음 {audit['horizon_steps']}개 슬롯
- 전체 후보 window: {audit['candidate_window_count']:,}개
- 연속성 통과 window: {audit['valid_window_count']:,}개
- 단절을 가로질러 제외한 window: {audit['excluded_window_count']:,}개

원본의 네 전력 열은 한 시간 안의 서로 다른 15분 최대수요전력이다. 시간 이상 일자를 복원하지 않으며, 그 일자를 가로지르는 입력 window도 만들지 않는다. 이 보고서는 데이터 품질 계약이며 모델 성능을 주장하지 않는다.
"""


def write_time_series_audit(project_root: Path) -> dict[str, object]:
    audit = audit_time_series_15m(project_root)
    report_dir = project_root / "reports" / "time_series_15m"
    config_dir = project_root / "artifacts" / "configs" / "time_series_15m"
    report_dir.mkdir(parents=True, exist_ok=True)
    config_dir.mkdir(parents=True, exist_ok=True)
    (report_dir / "data_validation.md").write_text(render_time_series_validation(audit), encoding="utf-8")
    (config_dir / "data_manifest.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    return audit
