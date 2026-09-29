"""검증 fold 산출물만 사용해 Phase 5 평가 보고서를 만든다."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score

from services.data import build_daily_records, find_raw_csv


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _weighted(rows: list[dict[str, str]], field: str, weights: dict[int, int]) -> float:
    numerator = sum(float(row[field]) * weights[int(row["fold"])] for row in rows)
    denominator = sum(weights[int(row["fold"])] for row in rows)
    return numerator / denominator


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def evaluate_phase5(project_root: Path, reports_dir: Path | None = None) -> None:
    reports = reports_dir or project_root / "reports"
    metrics = _rows(reports / "metrics_by_fold.csv")
    predictions = _rows(reports / "daily_predictions.csv")
    ablation = _rows(reports / "leakage_ablation.csv")
    manifest = json.loads((project_root / "artifacts" / "configs" / "fold_manifest.json").read_text(encoding="utf-8"))
    day_weights = {int(fold["fold"]): int(fold["valid_day_count"]) for fold in manifest["folds"]}
    slot_weights = {int(fold["fold"]): int(fold["valid_slot_count"]) for fold in manifest["folds"]}

    regression_rows: list[dict[str, object]] = []
    for task in ("slot_regression", "p_day_from_slots", "p_day_regression"):
        groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
        for row in metrics:
            if row["task"] == task:
                groups[(row["scenario"], row["model"])].append(row)
        weights = slot_weights if task == "slot_regression" else day_weights
        for (scenario, model), rows in sorted(groups.items()):
            regression_rows.append({
                "scenario": scenario, "model": model, "task": task,
                "mae": _weighted(rows, "mae", weights), "rmse": _weighted(rows, "rmse", weights),
                "denominator": sum(weights[int(row["fold"])] for row in rows),
            })

    coverage_rows: list[dict[str, object]] = []
    coverage_groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in metrics:
        if row["task"] == "p_day_from_slots":
            coverage_groups[(row["scenario"], row["model"])].append(row)
    for (scenario, model), rows in sorted(coverage_groups.items()):
        coverage_rows.append({
            "scenario": scenario, "model": model, "nominal_coverage": 0.90,
            "overall_slot_coverage": _weighted(rows, "coverage_90", slot_weights),
            "set_hit_at_3": _weighted(rows, "set_hit_at_3", day_weights),
            "slot_denominator": sum(slot_weights[int(row["fold"])] for row in rows),
            "day_denominator": sum(day_weights[int(row["fold"])] for row in rows),
        })
    _write_csv(reports / "uncertainty_coverage.csv", coverage_rows)

    risk_rows: list[dict[str, object]] = []
    for scenario in ("S0", "S1"):
        rows = [row for row in predictions if row["scenario"] == scenario]
        actual = np.asarray([int(row["risk_actual"]) for row in rows])
        probability = np.asarray([float(row["risk_probability"]) for row in rows])
        predicted = (probability >= 0.5).astype(int)
        risk_rows.append({
            "scenario": scenario, "days": len(rows), "positives": int(actual.sum()),
            "f1": float(f1_score(actual, predicted, zero_division=0)),
            "precision": float(precision_score(actual, predicted, zero_division=0)),
            "recall": float(recall_score(actual, predicted, zero_division=0)),
            "pr_auc": float(average_precision_score(actual, probability)),
            "brier": float(np.mean((actual - probability) ** 2)),
            "tn": int(np.sum((actual == 0) & (predicted == 0))),
            "fp": int(np.sum((actual == 0) & (predicted == 1))),
            "fn": int(np.sum((actual == 1) & (predicted == 0))),
            "tp": int(np.sum((actual == 1) & (predicted == 1))),
        })

    ablation_rows: list[dict[str, object]] = []
    for field in ("mae", "rmse"):
        clean = _weighted([{**row, field: row[f"without_personnel_{field}"]} for row in ablation], field, slot_weights)
        leaked = _weighted([{**row, field: row[f"with_personnel_{field}"]} for row in ablation], field, slot_weights)
        ablation_rows.append({"metric": field, "without_personnel": clean, "with_personnel": leaked, "difference": leaked - clean})

    records, _ = build_daily_records(find_raw_csv(project_root))
    production = {record.date.strftime("%Y-%m-%d"): record.production for record in records}
    strata_rows: list[dict[str, object]] = []
    for scenario in ("S0", "S1"):
        rows = [row for row in predictions if row["scenario"] == scenario]
        for label, selected in (
            ("production_zero", [row for row in rows if production[row["date"]] == 0]),
            ("high_risk_actual", [row for row in rows if row["risk_actual"] == "1"]),
        ):
            if selected:
                strata_rows.append({"scenario": scenario, "stratum": label, "days": len(selected), "direct_peak_mae": float(np.mean([abs(float(row["p_day_actual"]) - float(row["p_day_direct_peak"])) for row in selected]))})

    def table(rows: list[dict[str, object]], fields: list[str]) -> str:
        header = "| " + " | ".join(fields) + " |\n| " + " | ".join(["---"] * len(fields)) + " |"
        body = "\n".join("| " + " | ".join(f"{row[field]:.4f}" if isinstance(row[field], float) else str(row[field]) for field in fields) + " |" for row in rows)
        return header + "\n" + body

    report = f"""# Phase 5 평가

## 집계 방법

- 모든 값은 expanding walk-forward의 out-of-fold 결과만 사용했다. 슬롯 회귀는 검증 슬롯 수, 일일 피크·위험·우선순위는 검증 일 수로 가중 집계했다.
- `P_day`는 원본 라벨이 아닌 일 내 최대 15분 부하의 파생 지표다. S1은 목표일 생산계획이 00:00 전에 확정된다는 검증 필요 가정의 조건부 결과다.

## 회귀

{table(regression_rows, ["scenario", "model", "task", "mae", "rmse", "denominator"])}

## 위험 분류

{table(risk_rows, ["scenario", "days", "positives", "f1", "precision", "recall", "pr_auc", "brier", "tn", "fp", "fn", "tp"])}

## 우선순위와 불확실성

{table(coverage_rows, ["scenario", "model", "set_hit_at_3", "nominal_coverage", "overall_slot_coverage", "day_denominator"])}

전체 슬롯 coverage는 저장된 90% 잔차 구간 기준이다. 피크 조건부 coverage는 슬롯별 예측구간의 일자별 보존 결과가 없어 이 실행 산출물만으로 계산할 수 없다. 이는 다음 실행에서 보완할 측정 공백이다.

## 공장인원 누수 진단

{table(ablation_rows, ["metric", "without_personnel", "with_personnel", "difference"])}

공장인원 포함 결과는 누수 진단 전용이며 어떤 경우에도 배포 후보가 아니다.

## 오류 조건 관찰

{table(strata_rows, ["scenario", "stratum", "days", "direct_peak_mae"])}

생산량 0일과 실제 고위험일의 직접 피크 오차만 사후 층화했다. 반복 profile과 시간대별 슬롯 오차는 슬롯별 예측을 별도 저장하지 않아 이 산출물만으로 검증할 수 없으며, 인과 해석을 하지 않는다.
"""
    (reports / "phase5_evaluation.md").write_text(report, encoding="utf-8")
