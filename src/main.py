"""공장 전력 day-ahead 실험의 명령행 진입점."""

from __future__ import annotations

import argparse
from pathlib import Path

from services.data import audit_raw_csv, find_raw_csv, render_data_validation_report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    audit = audit_raw_csv(find_raw_csv(root))
    report = render_data_validation_report(audit, {
        "excluded_invalid_dates": audit["invalid_time_dates"],
        "excluded_invalid_day_count": len(audit["invalid_time_dates"]),
    })
    report_path = root / "reports" / "data_validation.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(f"데이터 감사 보고서 작성: {report_path}")
    if args.audit_only:
        return
    raise SystemExit("모델 실험 실행은 의존성 설치 후 구현됩니다. --audit-only를 사용하세요.")


if __name__ == "__main__":
    main()
