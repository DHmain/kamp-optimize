"""시간 누수 없이 day-ahead 전력 예측 실험을 실행한다."""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Iterable

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor, RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, f1_score, mean_absolute_error, mean_squared_error, precision_score, recall_score

from services.data import DailyRecord


SEED = 20260929
K_HOURS = 3
MIN_HISTORY_DAYS = 14
MIN_TRAIN_DAYS = 120
N_FOLDS = 4


def _daily_features(records: list[DailyRecord], index: int, scenario: str) -> list[float]:
    target = records[index]
    prior = records[:index]
    p_days = [record.p_day for record in prior]
    values = [
        float(target.weekday), float(target.day), float(target.month), target.price, target.labor_cost,
        p_days[-1], p_days[-7], float(np.mean(p_days[-7:])), float(np.max(p_days[-7:])),
    ]
    if scenario == "S1":
        values.append(target.production)
    return values


def _slot_dataset(records: list[DailyRecord], indices: Iterable[int], scenario: str, include_personnel: bool = False) -> tuple[np.ndarray, np.ndarray]:
    features: list[list[float]] = []
    labels: list[float] = []
    for index in indices:
        if index < MIN_HISTORY_DAYS:
            continue
        base = _daily_features(records, index, scenario)
        for slot, label in enumerate(records[index].slot_values):
            row = [*base, float(slot)]
            if include_personnel:
                # 목표일 동시간 전력에서 파생된 진단용 누수 변수이며 배포 입력이 아니다.
                hour = slot // 4
                row.append(records[index].personnel_by_hour[hour])
            features.append(row)
            labels.append(label)
    return np.asarray(features), np.asarray(labels)


def _daily_dataset(records: list[DailyRecord], indices: Iterable[int], scenario: str) -> tuple[np.ndarray, np.ndarray]:
    usable = [index for index in indices if index >= MIN_HISTORY_DAYS]
    return np.asarray([_daily_features(records, index, scenario) for index in usable]), np.asarray([records[index].p_day for index in usable])


def make_expanding_folds(records: list[DailyRecord]) -> list[tuple[list[int], list[int]]]:
    if len(records) < MIN_TRAIN_DAYS + N_FOLDS:
        raise ValueError("walk-forward fold에 필요한 유효 일자가 부족합니다.")
    base_size, remainder = divmod(len(records) - MIN_TRAIN_DAYS, N_FOLDS)
    validation_sizes = [base_size + int(fold < remainder) for fold in range(N_FOLDS)]
    folds: list[tuple[list[int], list[int]]] = []
    train_end = MIN_TRAIN_DAYS
    for validation_size in validation_sizes:
        folds.append((list(range(train_end)), list(range(train_end, train_end + validation_size))))
        train_end += validation_size
    return folds


def _metrics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(math.sqrt(mean_squared_error(actual, predicted))),
    }


def _classification_metrics(actual: np.ndarray, probability: np.ndarray) -> dict[str, float | int | None]:
    predicted = (probability >= 0.5).astype(int)
    pr_auc = float(average_precision_score(actual, probability)) if len(set(actual.tolist())) == 2 else None
    tn = int(np.sum((actual == 0) & (predicted == 0)))
    fp = int(np.sum((actual == 0) & (predicted == 1)))
    fn = int(np.sum((actual == 1) & (predicted == 0)))
    tp = int(np.sum((actual == 1) & (predicted == 1)))
    return {
        "f1": float(f1_score(actual, predicted, zero_division=0)),
        "precision": float(precision_score(actual, predicted, zero_division=0)),
        "recall": float(recall_score(actual, predicted, zero_division=0)),
        "pr_auc": pr_auc, "tn": tn, "fp": fp, "fn": fn, "tp": tp,
    }


def _positive_probability(model: object, features: np.ndarray) -> np.ndarray:
    probabilities = model.predict_proba(features)
    classes = model.classes_
    return probabilities[:, list(classes).index(1)] if 1 in classes else np.zeros(len(features))


def _calibrator(train_x: np.ndarray, labels: np.ndarray) -> LogisticRegression | None:
    split = max(20, int(len(train_x) * 0.8))
    if split >= len(train_x) or len(set(labels[split:].tolist())) < 2 or len(set(labels[:split].tolist())) < 2:
        return None
    rf = RandomForestClassifier(n_estimators=80, min_samples_leaf=2, random_state=SEED, n_jobs=1, class_weight="balanced")
    hgb = HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=15, learning_rate=0.05, random_state=SEED)
    rf.fit(train_x[:split], labels[:split])
    hgb.fit(train_x[:split], labels[:split])
    raw = ((_positive_probability(rf, train_x[split:]) + _positive_probability(hgb, train_x[split:])) / 2).reshape(-1, 1)
    return LogisticRegression(random_state=SEED).fit(raw, labels[split:])


def _set_hit_at_k(actual_slots: np.ndarray, predicted_slots: np.ndarray, k: int = K_HOURS) -> float:
    actual_hours = actual_slots.reshape(-1, 4).max(axis=1)
    predicted_hours = predicted_slots.reshape(-1, 4).max(axis=1)
    actual_top = set(np.argpartition(actual_hours, -k)[-k:].tolist())
    predicted_top = set(np.argpartition(predicted_hours, -k)[-k:].tolist())
    return len(actual_top & predicted_top) / k


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = sorted({field for row in rows for field in row})
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def render_feature_availability() -> str:
    return """# Feature 가용성 검토

## 기준시점과 데이터 정의

- 기준시점: 각 목표일 00:00. 이 시점 이후 확정되는 값은 S0/S1 feature로 사용하지 않는다.
- 슬롯 타깃 `p(d,h,q)`는 원본 네 전력열의 서로 다른 15분 최대수요전력이다.
- `P_hour`와 `P_day`는 각각 시간 내·일 내 최대 15분 부하의 **파생 지표**이며 원본 공식 라벨이 아니다.
- 시간 이상 일자 20210713·20210715는 목표일과 모든 lag 원천에서 제외한다.

## 승인 feature

| 시나리오 | 구현 feature | 원천·생성식 | 목표일 00시 가용성 | 판정·근거 |
| --- | --- | --- | --- | --- |
| S0 | `weekday`, `day`, `month` | 목표일 달력 | 가능 | 사전 확정 달력 정보 |
| S0 | `price`, `labor_cost` | 목표일 전기요금(계절), 인건비 | 가능 | 공식 정의상 사전 확정 가능한 달력성 정보 |
| S0 | `p_day_lag_1`, `p_day_lag_7` | 이전 유효 일자의 `P_day` | 가능 | 목표일보다 앞선 전력만 참조 |
| S0 | `p_day_mean_7`, `p_day_max_7` | 직전 7개 유효 일자의 `P_day` 평균·최대 | 가능 | 목표일과 이후 값을 포함하지 않음 |
| S0 | `slot_index` | 0–95 슬롯 식별자 | 가능 | 예측 요청 시점에 고정된 위치 정보 |
| S1 | `production` | 목표일 생산량 | 검증 필요 | ERP 계획이 목표일 00시 전에 확정·수정 금지라는 가정 하의 조건부 허용 |

현재 구현에서 S0 슬롯 feature는 위 S0 feature와 `slot_index` 10개, S1은 여기에 `production`을 더한 11개다. 일일 피크 모델은 `slot_index`를 제외한 동일 계약을 사용한다.

## 제외 및 확장 후보

| 구분 | 열 또는 파생값 | 판정 | 차단 또는 승격 조건 |
| --- | --- | --- | --- |
| 제외 | 목표일 기온·풍속·습도·강수량 | S0/S1 제외 | 실측 기상으로 보이며 예보 발행 시각이 확인되지 않음 |
| S2 후보 | 목표일 기상 예보 | 보류 | 예보 발행 시각과 목표일 00시 이용 가능성이 입증된 뒤 별도 feature 검토 |
| 제외 | `공장인원` | 누수 차단 | 동시간 `생산량 / (15분+30분+45분+60분)`과 일치; 누수 진단 ablation에만 사용 |
| 제외 | 목표일 또는 이후 전력, `P_hour`, `P_day` | 누수 차단 | target 또는 target 파생값은 feature가 될 수 없음 |
| 제외 | 제공 `평균` | 주모형 미사용 | 동시간 전력의 반올림 파생값이므로 목표일 사전 입력이 될 수 없음 |

## 공통 차단 규칙

- lag와 7일 통계는 목표일보다 앞선 canonical 유효 일자만 사용한다. 시간 이상 일자를 복원하거나 lag 원천으로 쓰지 않는다.
- 결측 처리, 인코딩, 이상치 기준, 임계값 Q95, 확률 보정, 잔차 구간은 각 walk-forward fold의 학습 구간에서만 적합한다.
- S1은 S0와 분리 평가·보고하며, ERP 등록·수정 시각이 확인되기 전까지 실제 배포 성능으로 해석하지 않는다.
- 새 feature 또는 입력 시점 변경은 이 검토를 다시 통과해야 한다.
"""


def render_experiment_design(folds: list[tuple[list[int], list[int]]], records: list[DailyRecord], cleaning: dict[str, object]) -> str:
    fold_rows = "\n".join(
        f"| {i + 1} | {records[train[0]].date:%Y-%m-%d} ~ {records[train[-1]].date:%Y-%m-%d} ({len(train)}일) | {records[valid[0]].date:%Y-%m-%d} ~ {records[valid[-1]].date:%Y-%m-%d} ({len(valid)}일, {len(valid) * 96}슬롯) |"
        for i, (train, valid) in enumerate(folds)
    )
    return f"""# 실험 설계서

## 데이터와 시점

- 목표: 목표일 00시 기준 다음 날 96개 원본 15분 최대수요전력 `p(d+1,h,q)`.
- `P_hour`와 `P_day`는 각각 시간 내·일 내 최대 15분 부하의 **파생 지표**이며 원본 공식 측정값이 아니다.
- canonical 유효 일자: {cleaning['canonical_day_count']}일. 시간 이상으로 제외한 일자: {', '.join(cleaning['excluded_invalid_dates'])} ({cleaning['excluded_invalid_day_count']}일, {cleaning['excluded_invalid_row_count']}행).
- 난수 시드: {SEED}. 원본: `data/raw/` CSV.

## 시나리오

- S0: 과거 전력, 달력, 계절 요금, 인건비만 사용.
- S1: S0와 목표일 생산량. ERP 확정 시각은 검증되지 않았으므로 배포 성능으로 해석하지 않는다.

## Walk-forward fold

| fold | 학습 기간 | 검증 기간 |
| ---: | --- | --- |
{fold_rows}

각 검증일은 정확히 한 fold에만 속하고, 첫 120일은 최초 학습 구간이며 이후 유효 일자는 검증 구간으로 빠짐없이 배정한다. 모든 전처리와 Q95, 확률 보정, 잔차 구간은 해당 fold 학습 구간에서만 계산한다. 랜덤 분할은 사용하지 않는다.

## 모델과 탐색 범위

| 모델 | 실행 설정 | 탐색 후보 범위 |
| --- | --- | --- |
| seasonal naive | 전주 동일 슬롯, 미존재 시 7일 평균 | 고정 기준선 |
| RF | 80 trees, leaf 2 | trees 80/160, leaf 1/2/4 |
| HGB | 100 iterations, leaf 15, learning rate 0.05 | iterations 100/200, leaf 15/31, rate 0.05/0.1 |
| soft voting | RF·HGB 평균 후 내부 시간순 보정 | 동일 후보 + 보정 사용 여부 |
| direct peak | RF 일일 `P_day` 회귀 | RF 후보와 동일 |

평가 지표는 슬롯·`P_day`의 MAE/RMSE, 위험 분류의 F1·precision·recall·PR-AUC·confusion matrix, 우선순위의 set-hit@{K_HOURS}, 90% 잔차 구간 coverage다. `공장인원` 포함 RF는 누수 진단 전용이다.
"""


def write_experiment_plan(
    records: list[DailyRecord],
    cleaning: dict[str, object],
    project_root: Path,
    reports_dir: Path | None = None,
) -> list[tuple[list[int], list[int]]]:
    folds = make_expanding_folds(records)
    reports = reports_dir or project_root / "reports"
    config_dir = project_root / "artifacts" / "configs"
    reports.mkdir(parents=True, exist_ok=True)
    config_dir.mkdir(parents=True, exist_ok=True)
    (reports / "experiment_design.md").write_text(render_experiment_design(folds, records, cleaning), encoding="utf-8")
    manifest_folds = [
        {
            "fold": fold_no,
            "train_start": records[train[0]].date.strftime("%Y-%m-%d"),
            "train_end": records[train[-1]].date.strftime("%Y-%m-%d"),
            "train_day_count": len(train),
            "valid_start": records[valid[0]].date.strftime("%Y-%m-%d"),
            "valid_end": records[valid[-1]].date.strftime("%Y-%m-%d"),
            "valid_day_count": len(valid),
            "valid_slot_count": len(valid) * 96,
        }
        for fold_no, (train, valid) in enumerate(folds, start=1)
    ]
    manifest = {
        "seed": SEED,
        "splitter": "expanding-window",
        "min_train_days": MIN_TRAIN_DAYS,
        "canonical_day_count": len(records),
        "excluded_invalid_dates": cleaning["excluded_invalid_dates"],
        "excluded_invalid_day_count": cleaning["excluded_invalid_day_count"],
        "excluded_invalid_row_count": cleaning["excluded_invalid_row_count"],
        "folds": manifest_folds,
    }
    (config_dir / "fold_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return folds


def run_experiment(
    records: list[DailyRecord],
    cleaning: dict[str, object],
    project_root: Path,
    reports_dir: Path | None = None,
) -> None:
    reports = reports_dir or project_root / "reports"
    folds = write_experiment_plan(records, cleaning, project_root, reports)
    (reports / "feature_availability.md").write_text(render_feature_availability(), encoding="utf-8")
    metric_rows: list[dict[str, object]] = []
    prediction_rows: list[dict[str, object]] = []
    ablation_rows: list[dict[str, object]] = []

    for fold_no, (train_indices, valid_indices) in enumerate(folds, start=1):
        for scenario in ("S0", "S1"):
            train_x, train_y = _slot_dataset(records, train_indices, scenario)
            valid_x, valid_y = _slot_dataset(records, valid_indices, scenario)
            rf = RandomForestRegressor(n_estimators=80, min_samples_leaf=2, random_state=SEED, n_jobs=1)
            hgb = HistGradientBoostingRegressor(max_iter=100, max_leaf_nodes=15, learning_rate=0.05, random_state=SEED)
            rf.fit(train_x, train_y)
            hgb.fit(train_x, train_y)
            slot_predictions = {"rf": rf.predict(valid_x), "hgb": hgb.predict(valid_x)}
            slot_predictions["soft_voting"] = (slot_predictions["rf"] + slot_predictions["hgb"]) / 2
            baseline = []
            for index in valid_indices:
                source = records[index - 7] if index >= 7 else records[index - 1]
                baseline.extend(source.slot_values)
            slot_predictions["seasonal_naive"] = np.asarray(baseline)
            train_soft = (rf.predict(train_x) + hgb.predict(train_x)) / 2
            residual_q90 = float(np.quantile(np.abs(train_y - train_soft), 0.90))

            train_day_x, train_pday = _daily_dataset(records, train_indices, scenario)
            valid_day_x, valid_pday = _daily_dataset(records, valid_indices, scenario)
            threshold = float(np.quantile(train_pday, 0.95))
            train_risk, valid_risk = (train_pday > threshold).astype(int), (valid_pday > threshold).astype(int)
            peak = RandomForestRegressor(n_estimators=80, min_samples_leaf=2, random_state=SEED, n_jobs=1).fit(train_day_x, train_pday)
            peak_prediction = peak.predict(valid_day_x)
            if len(set(train_risk.tolist())) == 2:
                risk_rf = RandomForestClassifier(n_estimators=80, min_samples_leaf=2, random_state=SEED, n_jobs=1, class_weight="balanced").fit(train_day_x, train_risk)
                risk_hgb = HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=15, learning_rate=0.05, random_state=SEED).fit(train_day_x, train_risk)
                raw_probability = (_positive_probability(risk_rf, valid_day_x) + _positive_probability(risk_hgb, valid_day_x)) / 2
                calibrator = _calibrator(train_day_x, train_risk)
                probability = calibrator.predict_proba(raw_probability.reshape(-1, 1))[:, 1] if calibrator else raw_probability
            else:
                probability = np.zeros(len(valid_day_x))

            for model, predicted in slot_predictions.items():
                row = {"fold": fold_no, "scenario": scenario, "model": model, "task": "slot_regression", **_metrics(valid_y, predicted)}
                metric_rows.append(row)
                predicted_days = predicted.reshape(-1, 96).max(axis=1)
                metric_rows.append({"fold": fold_no, "scenario": scenario, "model": model, "task": "p_day_from_slots", **_metrics(valid_pday, predicted_days), "set_hit_at_3": float(np.mean([_set_hit_at_k(valid_y[i * 96:(i + 1) * 96], predicted[i * 96:(i + 1) * 96]) for i in range(len(valid_pday))])), "coverage_90": float(np.mean(np.abs(valid_y - predicted) <= residual_q90))})
            metric_rows.append({"fold": fold_no, "scenario": scenario, "model": "direct_peak_rf", "task": "p_day_regression", **_metrics(valid_pday, peak_prediction)})
            metric_rows.append({"fold": fold_no, "scenario": scenario, "model": "calibrated_rf_hgb_soft_voting", "task": "peak_risk_classification", "threshold_q95": threshold, **_classification_metrics(valid_risk, probability), "calibration_brier": float(np.mean((probability - valid_risk) ** 2))})
            for day_offset, index in enumerate(valid_indices):
                prediction_rows.append({"fold": fold_no, "scenario": scenario, "date": records[index].date.strftime("%Y-%m-%d"), "p_day_actual": valid_pday[day_offset], "p_day_direct_peak": peak_prediction[day_offset], "risk_threshold_q95": threshold, "risk_actual": int(valid_risk[day_offset]), "risk_probability": probability[day_offset]})

            if scenario == "S0":
                leak_train_x, _ = _slot_dataset(records, train_indices, scenario, include_personnel=True)
                leak_valid_x, _ = _slot_dataset(records, valid_indices, scenario, include_personnel=True)
                leak_model = RandomForestRegressor(n_estimators=80, min_samples_leaf=2, random_state=SEED, n_jobs=1).fit(leak_train_x, train_y)
                clean_metrics = _metrics(valid_y, slot_predictions["rf"])
                leak_metrics = _metrics(valid_y, leak_model.predict(leak_valid_x))
                ablation_rows.append({"fold": fold_no, "model": "rf", "without_personnel_mae": clean_metrics["mae"], "with_personnel_mae": leak_metrics["mae"], "without_personnel_rmse": clean_metrics["rmse"], "with_personnel_rmse": leak_metrics["rmse"], "interpretation": "누수 진단 전용; 배포 모델 금지"})

    _write_csv(reports / "metrics_by_fold.csv", metric_rows)
    _write_csv(reports / "model_comparison.csv", metric_rows)
    _write_csv(reports / "leakage_ablation.csv", ablation_rows)
    _write_csv(reports / "daily_predictions.csv", prediction_rows)
