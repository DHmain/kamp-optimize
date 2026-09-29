# Time Series 15m Phase 4 평가

판정: 통과

평가 대상: time_series_15m Phase 4, 2026-09-29 17:35 KST

## 진행도와 방법 검토

동일 manifest의 4개 fold와 12,768개 out-of-fold target에 대해 네 비교 모델이 모두 평가됐다. 예측 파일은 모델·fold·timestamp별 중복이 없고 지표 재계산이 일치한다. 입력은 96개 과거 전력과 target 달력 feature로 한정했다.

## 결과 의미

전체 가중 MAE는 Random Forest 4.3585로 가장 낮고, HistGradientBoosting 5.4398, 전주 기준선 20.4743, 전일 기준선 38.9857 순이다. 이 결과는 현재 S0-rolling 계약에서 트리 모델이 단순 반복 기준선보다 낮은 1-step 오차를 보인다는 관측 사실이다.

## 원인 분석과 대안

관측 사실: 최근 96-slot 부하열을 입력한 트리 모델이 전일·전주 동일 슬롯보다 낮은 오차를 보였다. 합리적 가설은 단순 주기 반복만으로는 최근 단기 상태 변화를 반영하지 못한다는 것이다. 원인은 설비나 공정으로 특정할 수 없다. Phase 5에서는 딥러닝 모델이 같은 이득을 재현하는지, fold 분산과 피크 구간 MAE를 함께 비교해야 한다.

## 다음 gate

Phase 5 진행 가능. 모든 딥러닝 모델은 동일 12,768개 out-of-fold timestamp와 train-only 정규화·early stopping 경계를 사용해야 한다.
