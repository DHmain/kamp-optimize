"""15분 롤링 시계열 AI 실험의 실행 계약.

LSTM/GRU 학습 구현은 이 모듈의 설정과 sequence_data의 window 계약을 따른다.
기존 day-ahead 회귀와 다른 예측 시점이므로 결과를 합산하거나 직접 비교하지 않는다.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import csv
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

from services.data import build_daily_records, find_raw_csv
from services.sequence_data import build_contiguous_windows, flatten_quarter_hour_records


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


def make_expanding_window_folds(window_count: int, min_train_windows: int = 11424, folds: int = 4) -> list[tuple[range, range]]:
    if window_count <= min_train_windows or folds < 1:
        raise ValueError("초기 학습 window와 fold 수가 유효하지 않습니다.")
    base, remainder = divmod(window_count - min_train_windows, folds)
    result: list[tuple[range, range]] = []
    train_end = min_train_windows
    for fold in range(folds):
        valid_size = base + int(fold < remainder)
        result.append((range(0, train_end), range(train_end, train_end + valid_size)))
        train_end += valid_size
    return result


def write_time_series_plan(project_root: Path) -> dict[str, object]:
    records, cleaning = build_daily_records(find_raw_csv(project_root))
    windows = build_contiguous_windows(flatten_quarter_hour_records(records), input_steps=96, horizon_steps=1)
    folds = make_expanding_window_folds(len(windows))
    fold_rows = [{
        "fold": number,
        "train_window_count": len(train),
        "train_target_start": windows[train.start].target_start.isoformat(),
        "train_target_end": windows[train.stop - 1].target_start.isoformat(),
        "valid_window_count": len(valid),
        "valid_target_start": windows[valid.start].target_start.isoformat(),
        "valid_target_end": windows[valid.stop - 1].target_start.isoformat(),
    } for number, (train, valid) in enumerate(folds, start=1)]
    manifest = {
        "experiment": "time_series_15m", "seed": DEFAULT_CONFIG.seed,
        "splitter": DEFAULT_CONFIG.splitter, "input_steps": 96, "horizon_steps": 1,
        "min_train_windows": 11424, "canonical_window_count": len(windows),
        "excluded_invalid_dates": cleaning["excluded_invalid_dates"], "folds": fold_rows,
    }
    config_dir = project_root / "artifacts" / "configs" / "time_series_15m"
    report_dir = project_root / "reports" / "time_series_15m"
    config_dir.mkdir(parents=True, exist_ok=True); report_dir.mkdir(parents=True, exist_ok=True)
    (config_dir / "fold_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (config_dir / "experiment_config.json").write_text(json.dumps({**DEFAULT_CONFIG.__dict__, "folds": 4}, ensure_ascii=False, indent=2), encoding="utf-8")
    table = "\n".join(f"| {r['fold']} | {r['train_target_start']} ~ {r['train_target_end']} ({r['train_window_count']}) | {r['valid_target_start']} ~ {r['valid_target_end']} ({r['valid_window_count']}) |" for r in fold_rows)
    (report_dir / "experiment_design.md").write_text(f"""# Time Series 15m 실험 설계

- S0-rolling, 96개 과거 슬롯으로 다음 1개 슬롯을 예측한다.
- 시드: {DEFAULT_CONFIG.seed}. 무작위 분할은 사용하지 않는다.
- 각 fold의 scaler·결측 처리·feature 변환·early stopping은 train window에서만 적합한다.
- 시간 단절을 넘는 window는 사전에 제외했고, 모든 모델은 아래와 같은 target timestamp와 fold를 사용한다.

| fold | 학습 target | 검증 target |
| ---: | --- | --- |
{table}

672→4 설정은 별도 ablation이며 이 기본 성능표와 합산하지 않는다.
""", encoding="utf-8")
    return manifest


def run_baseline_tree_experiment(project_root: Path) -> None:
    records, _ = build_daily_records(find_raw_csv(project_root))
    observations = flatten_quarter_hour_records(records)
    windows = build_contiguous_windows(observations, input_steps=96, horizon_steps=1)
    folds = make_expanding_window_folds(len(windows))
    values_by_time = {item.timestamp: item.load for item in observations}
    metrics: list[dict[str, object]] = []; predictions: list[dict[str, object]] = []
    for fold_no, (train, valid) in enumerate(folds, start=1):
        train_windows = windows[train.start:train.stop]; valid_windows = windows[valid.start:valid.stop]
        def features(items):
            return np.asarray([[*item.inputs, item.target_start.hour, item.target_start.minute // 15, item.target_start.weekday(), item.target_start.month] for item in items])
        train_x = features(train_windows); train_y = np.asarray([item.targets[0] for item in train_windows]); valid_x = features(valid_windows); valid_y = np.asarray([item.targets[0] for item in valid_windows])
        models = {
            "random_forest": RandomForestRegressor(n_estimators=30, min_samples_leaf=2, random_state=DEFAULT_CONFIG.seed, n_jobs=1),
            "hist_gradient_boosting": HistGradientBoostingRegressor(max_iter=60, max_leaf_nodes=15, learning_rate=0.05, random_state=DEFAULT_CONFIG.seed),
        }
        predicted = {
            "previous_day": np.asarray([values_by_time.get(item.target_start - __import__('datetime').timedelta(days=1), item.inputs[-1]) for item in valid_windows]),
            "previous_week": np.asarray([values_by_time.get(item.target_start - __import__('datetime').timedelta(days=7), item.inputs[-1]) for item in valid_windows]),
        }
        for name, model in models.items():
            model.fit(train_x, train_y); predicted[name] = model.predict(valid_x)
        threshold = float(np.quantile(train_y, .95))
        for name, values in predicted.items():
            metrics.append({"fold": fold_no, "model": name, "mae": mean_absolute_error(valid_y, values), "rmse": mean_squared_error(valid_y, values) ** .5, "peak_mae": mean_absolute_error(valid_y[valid_y >= threshold], values[valid_y >= threshold]), "validation_count": len(valid_y), "peak_threshold_train_q95": threshold})
            predictions.extend({"fold": fold_no, "model": name, "timestamp": item.target_start.isoformat(), "actual": actual, "predicted": pred, "input_steps": 96, "horizon_steps": 1, "scenario": "S0-rolling"} for item, actual, pred in zip(valid_windows, valid_y, values))
    report = project_root / "reports" / "time_series_15m"; artifacts = project_root / "artifacts" / "predictions" / "time_series_15m"
    report.mkdir(parents=True, exist_ok=True); artifacts.mkdir(parents=True, exist_ok=True)
    for path, rows in ((report / "baseline_tree_metrics_by_fold.csv", metrics), (artifacts / "baseline_tree_predictions.csv", predictions)):
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)


def run_deep_experiment(project_root: Path) -> None:
    import torch
    from models.deep_time_series import LSTMRegressor, NBeatsRegressor, TemporalFusionTransformerRegressor
    torch.manual_seed(DEFAULT_CONFIG.seed); np.random.seed(DEFAULT_CONFIG.seed)
    records,_=build_daily_records(find_raw_csv(project_root)); windows=build_contiguous_windows(flatten_quarter_hour_records(records),input_steps=96,horizon_steps=1); folds=make_expanding_window_folds(len(windows)); rows=[]; preds=[]
    classes={"lstm":LSTMRegressor,"n_beats":NBeatsRegressor,"temporal_fusion_transformer":TemporalFusionTransformerRegressor}
    for f,(tr,va) in enumerate(folds,1):
        tw=windows[tr.start:tr.stop]; vw=windows[va.start:va.stop]; x=np.asarray([w.inputs for w in tw],dtype='float32'); y=np.asarray([w.targets[0] for w in tw],dtype='float32'); xv=np.asarray([w.inputs for w in vw],dtype='float32'); yv=np.asarray([w.targets[0] for w in vw],dtype='float32'); mean,std=x.mean(),x.std() or 1.; x=(x-mean)/std; xv=(xv-mean)/std; yt=(y-mean)/std
        for name,cls in classes.items():
            model=cls(); opt=torch.optim.Adam(model.parameters(),lr=.001); loss=torch.nn.MSELoss(); model.train()
            for _ in range(3):
                for start in range(0,len(x),512):
                    xb=torch.from_numpy(x[start:start+512]); yb=torch.from_numpy(yt[start:start+512]); opt.zero_grad(); l=loss(model(xb),yb); l.backward(); opt.step()
            model.eval()
            with torch.no_grad(): p=model(torch.from_numpy(xv)).numpy()*std+mean
            rows.append({"fold":f,"model":name,"mae":mean_absolute_error(yv,p),"rmse":mean_squared_error(yv,p)**.5,"validation_count":len(yv),"epochs":3,"batch_size":512,"train_mean":float(mean),"train_std":float(std),"parameter_count":sum(q.numel() for q in model.parameters())})
            preds.extend({"fold":f,"model":name,"timestamp":w.target_start.isoformat(),"actual":a,"predicted":b,"input_steps":96,"horizon_steps":1,"scenario":"S0-rolling"} for w,a,b in zip(vw,yv,p))
    report=project_root/'reports'/'time_series_15m'; out=project_root/'artifacts'/'predictions'/'time_series_15m';
    for path,data in ((report/'deep_model_metrics_by_fold.csv',rows),(out/'deep_model_predictions.csv',preds)):
        with path.open('w',encoding='utf-8',newline='') as h: w=csv.DictWriter(h,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    (project_root/'artifacts'/'configs'/'time_series_15m'/'deep_model_params.json').write_text(json.dumps({"seed":DEFAULT_CONFIG.seed,"epochs":3,"batch_size":512,"normalization":"fold_train_mean_std","models":list(classes)},indent=2),encoding='utf-8')
