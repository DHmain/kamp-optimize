# Phase 5 — 피크 위험·우선순위·누수 진단 평가

## 목적

회귀 정확도와 운영상 피크 위험 판단을 분리해 평가하고, 성능 수치가 정보 누수에서 나온 것이 아닌지 검증한다.

## 평가 항목

| 과제 | 평가 단위 | 지표 |
|---|---|---|
| 15분 슬롯 예측 | 96개 원본 슬롯 | MAE, RMSE |
| 일일 피크 회귀 | 파생 `P_day` | MAE, RMSE |
| 피크 이상 위험 | fold 학습 Q95 초과 | F1, precision, recall, PR-AUC, confusion matrix |
| 확인 우선순위 | 상위 K 시간 블록 | set-hit@K, K와 블록 정의 |
| 불확실성 | 예측구간 또는 보정 확률 | 명목 대비 실제 coverage, calibration |

## 필수 분석

1. 모든 지표를 fold별로 산출한 뒤, 집계 방법과 분모를 명시해 전체 결과를 제시한다.
2. 생산량 0일, 고부하일, 반복 profile, 특정 시간대 등은 삭제 근거가 아니라 오류 조건 가설로 층화해 관찰한다.
3. 공장인원 포함 변형은 S0와 별도의 누수 진단으로만 실행한다. feature가 없을 때와의 성능 차이 및 산식 근거를 `reports/leakage_ablation.csv`에 기록한다.
4. coverage가 전체 평균에서 좋아도 피크 조건부 coverage와 high-risk false negative를 따로 점검한다.

## 해석 경계

- 공장인원 ablation의 높은 성능은 배포 가능성을 뜻하지 않고 누수 위험의 증거다.
- direct peak 모델 또는 S1이 좋더라도 동일 fold에서의 관측 결과일 뿐, 현장 성능·인과효과·요금 절감을 보장하지 않는다.

## 통과 기준

- 피크 임계값과 보정기가 fold 밖 자료를 사용하지 않았음을 검증한다.
- 누수 ablation은 최종 후보 모델 표와 분리되고, S1 가정은 결과 표에도 유지된다.

## 실행 기록 (2026-09-29)

- `--evaluate-only`로 `reports/phase5_evaluation.md`와 `reports/uncertainty_coverage.csv`를 생성했다. 모든 수치는 out-of-fold 결과를 슬롯 수 또는 일 수로 가중 집계했다.
- seasonal naive가 S0/S1 모두에서 가장 낮은 슬롯 MAE(23.4309)와 파생 `P_day` MAE(30.5704)를 보였다. 이 관찰은 해당 fold의 비교 결과이며 배포 성능을 뜻하지 않는다.
- 위험 분류는 S0/S1 모두 실제 고위험 17일 중 1일만 탐지해 recall 0.0588, false negative 16건이다. 명목 90% 구간의 전체 슬롯 coverage는 0.4049~0.6742로 낮다.
- 공장인원 포함 RF는 S0 RF보다 MAE가 23.2632 낮지만 누수 진단 전용이다. 피크 조건부 coverage와 반복 profile·시간대별 슬롯 오류는 저장 산출물 부족으로 계산하지 못해 제한사항으로 남겼다.
