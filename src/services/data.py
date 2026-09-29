"""원본 CSV를 변경하지 않고 감사·일 단위 구조화한다."""

from __future__ import annotations

import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


POWER_COLUMNS = ("15분", "30분", "45분", "60분")
REQUIRED_COLUMNS = (
    "날짜", "시간", *POWER_COLUMNS, "평균", "생산량", "기온", "풍속", "습도", "강수량",
    "전기요금(계절)", "day", "d", "m", "공장인원", "인건비",
)


@dataclass(frozen=True)
class DailyRecord:
    date: datetime
    slot_values: tuple[float, ...]
    production: float
    price: float
    weekday: int
    day: int
    month: int
    labor_cost: float
    personnel_by_hour: tuple[float, ...]

    @property
    def p_day(self) -> float:
        return max(self.slot_values)


def find_raw_csv(project_root: Path) -> Path:
    candidates = sorted((project_root / "data" / "raw").glob("*.csv"))
    if len(candidates) != 1:
        raise ValueError(f"data/raw에 원본 CSV가 하나여야 합니다. 발견 수: {len(candidates)}")
    return candidates[0]


def read_raw_rows(raw_path: Path) -> list[dict[str, str]]:
    with raw_path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _as_float(value: str) -> float:
    return float(value.strip())


def audit_raw_csv(raw_path: Path) -> dict[str, Any]:
    rows = read_raw_rows(raw_path)
    if not rows:
        raise ValueError("원본 CSV가 비어 있습니다.")
    columns = tuple(rows[0])
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(columns))
    if missing_columns:
        raise ValueError(f"필수 열이 없습니다: {missing_columns}")

    missing = {column: sum(not row[column].strip() for row in rows) for column in columns}
    duplicate_rows = len(rows) - len({tuple(row[column] for column in columns) for row in rows})
    dates = [datetime.strptime(row["날짜"], "%Y%m%d") for row in rows]
    invalid_time_rows = [row for row in rows if not 0 <= int(row["시간"]) <= 23]
    invalid_dates = sorted({row["날짜"] for row in invalid_time_rows})
    average_differences = [
        abs(_as_float(row["평균"]) - sum(_as_float(row[col]) for col in POWER_COLUMNS) / 4)
        for row in rows
    ]
    personnel_rows = [row for row in rows if row["공장인원"].strip()]
    personnel_matches = sum(
        abs(
            _as_float(row["공장인원"])
            - _as_float(row["생산량"]) / sum(_as_float(row[col]) for col in POWER_COLUMNS)
        )
        < 1e-8
        for row in personnel_rows
    )
    days: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        days[row["날짜"]].append(row)
    complete_valid_days = sum(
        len(day_rows) == 24 and {int(row["시간"]) for row in day_rows} == set(range(24))
        for day_rows in days.values()
    )
    return {
        "raw_path": raw_path.as_posix(),
        "sha256": hashlib.sha256(raw_path.read_bytes()).hexdigest(),
        "row_count": len(rows),
        "column_count": len(columns),
        "columns": list(columns),
        "date_min": min(dates).strftime("%Y-%m-%d"),
        "date_max": max(dates).strftime("%Y-%m-%d"),
        "missing": missing,
        "duplicate_rows": duplicate_rows,
        "invalid_time_row_count": len(invalid_time_rows),
        "invalid_time_dates": invalid_dates,
        "complete_valid_day_count": complete_valid_days,
        "average_exact_match_count": sum(diff == 0 for diff in average_differences),
        "average_max_absolute_difference": max(average_differences),
        "personnel_nonmissing_count": len(personnel_rows),
        "personnel_formula_match_count": personnel_matches,
    }


def build_daily_records(raw_path: Path) -> tuple[list[DailyRecord], dict[str, Any]]:
    rows = read_raw_rows(raw_path)
    by_date: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        by_date[row["날짜"]].append(row)
    invalid_dates: set[str] = set()
    records: list[DailyRecord] = []
    for date_text, day_rows in by_date.items():
        hours = [int(row["시간"]) for row in day_rows]
        if len(day_rows) != 24 or set(hours) != set(range(24)):
            invalid_dates.add(date_text)
            continue
        ordered_rows = sorted(day_rows, key=lambda row: int(row["시간"]))
        slot_values = tuple(_as_float(row[column]) for row in ordered_rows for column in POWER_COLUMNS)
        first = ordered_rows[0]
        records.append(
            DailyRecord(
                date=datetime.strptime(date_text, "%Y%m%d"),
                slot_values=slot_values,
                production=_as_float(first["생산량"]),
                price=_as_float(first["전기요금(계절)"]),
                weekday=int(first["day"]),
                day=int(first["d"]),
                month=int(first["m"]),
                labor_cost=_as_float(first["인건비"]),
                personnel_by_hour=tuple(_as_float(row["공장인원"]) if row["공장인원"].strip() else 0.0 for row in ordered_rows),
            )
        )
    records.sort(key=lambda record: record.date)
    return records, {
        "canonical_day_count": len(records),
        "excluded_invalid_dates": sorted(invalid_dates),
        "excluded_invalid_day_count": len(invalid_dates),
        "excluded_invalid_row_count": sum(len(by_date[date_text]) for date_text in invalid_dates),
    }


def render_data_validation_report(audit: dict[str, Any], cleaning: dict[str, Any]) -> str:
    missing_rows = "\n".join(f"| {name} | {count} |" for name, count in audit["missing"].items())
    invalid_dates = ", ".join(cleaning["excluded_invalid_dates"]) or "없음"
    return f"""# 데이터 검증 보고서

## 확정 사실

- 입력 원본: `{audit['raw_path']}`
- SHA-256: `{audit['sha256']}`
- 행·열 수: {audit['row_count']:,}행, {audit['column_count']}열
- 날짜 범위: {audit['date_min']}부터 {audit['date_max']}까지
- 중복 완전 행: {audit['duplicate_rows']}행
- 유효한 24시간 일자: {audit['complete_valid_day_count']}일
- 시간 범위 밖 행: {audit['invalid_time_row_count']}행. 대상 일자: {invalid_dates}
- 실험에서 위 시간 이상 일자는 시간순으로 복원하지 않고 목표일·lag 원천에서 모두 제외한다.
- `평균`과 4개 전력 열의 재계산 평균은 {audit['average_exact_match_count']:,}행에서 정확히 일치하며 최대 절대 차이는 {audit['average_max_absolute_difference']:.1f}이다.
- `공장인원` 비결측 {audit['personnel_nonmissing_count']:,}행 중 {audit['personnel_formula_match_count']:,}행이 `생산량 / (15분+30분+45분+60분)`과 허용오차 `1e-8` 안에서 일치한다. 주모형 feature에서 제외한다.

## 결측

| 열 | 결측 행 수 |
| --- | ---: |
{missing_rows}

## 정의와 제한

- `15분`, `30분`, `45분`, `60분`은 누적값이 아니라 한 시간 내 서로 다른 15분 최대수요전력이다.
- `P_hour`와 `P_day`는 원본 공식 측정값이 아닌 파생 지표다.
- ERP 생산계획의 등록·수정 시각과 기상 예보 발행 시각은 **검증 필요**다.
- 원본 CSV는 읽기 전용으로 유지했고, 정제 대상은 실행 중 `data/processed/`에만 기록한다.

## 재현 명령

```powershell
python src/main.py --audit-only
```
"""
