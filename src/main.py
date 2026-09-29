"""공장 전력 day-ahead 실험의 명령행 진입점."""

from __future__ import annotations

import argparse
from pathlib import Path

from services.data import audit_raw_csv, build_daily_records, find_raw_csv, render_data_validation_report
from services.evaluation import evaluate_phase5
from services.experiment import run_experiment, write_experiment_plan


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--audit-only", action="store_true")
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--evaluate-only", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    regression_reports = root / "reports" / "regression"
    audit = audit_raw_csv(find_raw_csv(root))
    report = render_data_validation_report(audit, {
        "excluded_invalid_dates": audit["invalid_time_dates"],
        "excluded_invalid_day_count": len(audit["invalid_time_dates"]),
    })
    report_path = regression_reports / "data_validation.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(f"데이터 감사 보고서 작성: {report_path}")
    if args.audit_only:
        return
    if args.evaluate_only:
        evaluate_phase5(root, regression_reports)
        print("Phase 5 평가 작성: reports/regression/phase5_evaluation.md와 reports/regression/uncertainty_coverage.csv를 확인하세요.")
        return
    records, cleaning = build_daily_records(find_raw_csv(root))
    if args.plan_only:
        write_experiment_plan(records, cleaning, root, regression_reports)
        print("walk-forward 계획 작성: reports/regression/experiment_design.md와 artifacts/configs/fold_manifest.json을 확인하세요.")
        return
    run_experiment(records, cleaning, root, regression_reports)
    print("walk-forward 실험 완료: reports/regression/와 artifacts/configs/fold_manifest.json을 확인하세요.")


if __name__ == "__main__":
    main()
