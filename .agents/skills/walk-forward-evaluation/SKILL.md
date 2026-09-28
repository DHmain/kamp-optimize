---
name: walk-forward-evaluation
description: 시계열 순서를 보존한 day-ahead 실험의 시나리오, fold, 학습 경계, 모델 평가 지표를 설계하거나 검증할 때 사용한다.
---

# Walk-forward 평가

입력 feature는 `reports/feature_availability.md`에서 승인된 항목만 사용한다. 무작위 분할과 전체 데이터 사전 적합은 금지한다.

1. 목표를 다음 날 96개 15분 최대수요전력 예측과 일일 `P_day` 피크 위험 평가로 분리한다. `P_hour`와 `P_day`는 원본 라벨이 아닌 파생 지표임을 명시한다.
2. 날짜 경계를 보존하는 expanding 또는 rolling walk-forward fold를 정의하고, 각 fold의 학습·검증 날짜와 시간 이상 행 제외 결과를 manifest로 저장한다.
3. 결측 처리, feature 변환, 인코딩, 이상치 기준, Q95 임계값, 보정기는 해당 fold 학습 구간에서만 적합한다. 검증 또는 이후 fold의 값은 적합에 사용하지 않는다.
4. S0와 S1을 별도 실행으로 구성한다. S1은 생산계획이 목표일 00시에 확정된다는 가정과 함께 보고하며, 배포 성능으로 단정하지 않는다.
5. 전주 동일 슬롯 기준선, Random Forest, HistGradientBoosting, 확률보정 soft voting, 직접 일일 피크 회귀 ablation을 같은 fold에서 비교한다. `공장인원` ablation은 누수 진단 결과로 분리한다.
6. 슬롯과 일일 피크 회귀에는 MAE와 RMSE, 피크 이상 분류에는 F1·precision·recall·PR-AUC·confusion matrix, 경보 우선순위에는 set-hit@K, 불확실성에는 coverage를 산출한다.
7. 설정, seed, feature 목록, fold 경계, 제외 행 수, 모델 파라미터, 예측 경로를 기록하고 `reports/experiment_design.md` 및 실행 산출물에 남긴다.

Q95와 calibration은 fold 밖 데이터로 계산하지 않는다. 평가 결과가 없으면 모델 우열이나 배포 가능성을 결론내리지 않는다.
