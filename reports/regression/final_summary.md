# 최종 실험 요약

## 결론

본 실험은 15분 단위 공장 전력 수요와 일일 피크 위험을 day-ahead 조건에서 예측하는 재현 가능한 기준선을 만들었다. 그러나 현재 결과만으로 운영 배포를 권고하지 않는다. 엄격한 배포 조건인 S0에서 계절 나이브 기준선이 모든 학습 모델보다 낮은 슬롯 오차를 보였고, 피크 위험 분류는 재현율 0.0588, 90% 구간의 관측 포함률은 최대 0.6742로 운영 의사결정에 부족하다.

S1은 사전 확정 생산계획을 안다고 가정한 분석 시나리오다. S1의 입력 가용 시점은 ERP 확인 전까지 미검증이며, S0보다 뚜렷한 성능 이득도 확인되지 않았다. 따라서 현재 운영 후보는 S0 계절 나이브를 비교 기준으로만 유지하고, 배포 판단은 보류한다.

## 데이터와 재현성 범위

- 입력: `data/raw/okm_augumented_2021.csv` (SHA-256 `8f7af2e49366c93e1d6f5fdef4b5e350066c1792ac463c2c2886e370f4674830`)
- 감사 결과: 6,168행, 18열이며 정상 일자는 255일이다. `20210713`, `20210715`의 시간 이상 48행은 학습과 평가에서 제외했다.
- 목표: 15분 전력 슬롯 4개와 그 합계인 일일 피크 수요 `p_day`이다.
- 시드: `20260929`이며, 4개 expanding walk-forward fold를 사용했다. 무작위 분할은 사용하지 않았다.
- 입력 구분: S0은 달력·요금·노무비·과거 전력 지연값 및 7일 통계만 사용한다. S1은 여기에 생산량을 추가한 가정 시나리오다. `공장인원`은 동시점 전력과 생산량으로부터 완전히 재구성되는 누수 변수이므로 두 시나리오 모두 최종 입력에서 제외했다.

## 평가 결과

### 15분 슬롯 예측

| 시나리오 | 모델 | MAE | RMSE |
| --- | --- | ---: | ---: |
| S0 | 계절 나이브 | 23.4309 | 39.9233 |
| S0 | HistGradientBoosting | 33.3203 | 46.7326 |
| S0 | RandomForest | 41.6399 | 62.6555 |
| S0 | 소프트 앙상블 | 36.9619 | 53.7183 |
| S1 | 계절 나이브 | 23.4309 | 39.9233 |
| S1 | HistGradientBoosting | 31.7167 | 45.1996 |
| S1 | RandomForest | 41.6986 | 62.9444 |
| S1 | 소프트 앙상블 | 36.1944 | 53.1130 |

### 일일 피크와 위험

| 시나리오 | 방법 | p_day MAE | p_day RMSE |
| --- | --- | ---: | ---: |
| S0 | 슬롯 합산 계절 나이브 | 30.5704 | 50.7261 |
| S0 | 직접 피크 RandomForest | 47.1893 | 60.5169 |
| S1 | 슬롯 합산 계절 나이브 | 30.5704 | 50.7261 |
| S1 | 직접 피크 RandomForest | 48.5950 | 62.2797 |

135개 평가일 중 실제 위험일은 17일이다. S0과 S1의 직접 피크 위험 분류는 모두 정밀도 1.0000, 재현율 0.0588, F1 0.1111이었다. S0/S1의 PR-AUC는 0.2561/0.2602, Brier score는 0.1062/0.1076이었다. 혼동행렬은 TN 118, FP 0, FN 16, TP 1로 위험일을 놓치는 비율이 높다.

90% 예측구간의 슬롯 단위 관측 포함률은 S0에서 HistGradientBoosting 0.4049, RandomForest 0.4847, 계절 나이브 0.6742, 소프트 앙상블 0.4616이었다. S1도 최대 0.6742에 그쳤다. 위험 판단용으로 보기에 충분히 보정되지 않은 구간이다.

## 누수 차단 점검

S0 RandomForest에서 `공장인원`을 제거한 경우 슬롯 MAE/RMSE는 41.6399/62.6555였고, 진단 전용으로 이 변수를 넣으면 18.3768/28.4472가 되었다. MAE가 23.2632, RMSE가 34.2083 낮아지는 비현실적 개선은 동시점 정보 누수를 뒷받침한다. 이 변수는 배포 모델 및 공식 성능 비교에 사용하지 않았다.

## 제한사항과 다음 검증

- S1 생산량은 예측 시점에 확정되는 ERP 계획이라는 증거가 아직 없다. 확인 전에는 S0만 배포 가능 시나리오다.
- 날씨 관측의 발행 시점이 검증되지 않아 feature에서 제외했다.
- 슬롯별 예측과 구간을 일자별로 저장하지 않아, 피크 조건부 포함률·반복 프로파일별 오차·시간대별 오차는 이번 산출물에서 계산하지 못했다.
- 생산량 0일의 직접 피크 MAE는 S0 54.5853, S1 55.8565이고, 실제 고위험 17일의 MAE는 S0 45.7361, S1 47.1521이다. 운영 전 이 구간의 표본 확대와 오류 원인 분석이 필요하다.

다음 단계는 ERP 생산계획 확정 시점과 기상 데이터 발행 시점을 문서화하고, 각 평가일의 슬롯별 예측·구간·임계값을 저장한 뒤 피크 조건부 보정과 위험 재현율 기준을 다시 검증하는 것이다.

## 산출물과 재실행

- 데이터 감사: `reports/regression/data_validation.md`
- feature 가용성: `reports/regression/feature_availability.md`
- 설계와 fold: `reports/regression/experiment_design.md`, `artifacts/configs/fold_manifest.json`
- 모델 결과: `reports/regression/metrics_by_fold.csv`, `reports/regression/model_comparison.csv`, `reports/regression/leakage_ablation.csv`, `reports/regression/daily_predictions.csv`
- 사후 평가: `reports/regression/phase5_evaluation.md`, `reports/regression/uncertainty_coverage.csv`

```powershell
.\.venv\Scripts\python.exe src/main.py --audit-only
.\.venv\Scripts\python.exe src/main.py --plan-only
.\.venv\Scripts\python.exe src/main.py
.\.venv\Scripts\python.exe src/main.py --evaluate-only
.\.venv\Scripts\python.exe -m pytest tests
```
