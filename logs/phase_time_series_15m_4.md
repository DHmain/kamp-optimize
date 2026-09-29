# Time Series 15m Phase 4 보고

- 완료 시각: 2026-09-29 17:35 KST
- 실행 범위: 동일한 4개 expanding fold에서 전일·전주 기준선, Random Forest, HistGradientBoosting을 S0-rolling 96→1 계약으로 평가했다.
- 산출물: `baseline_tree_metrics_by_fold.csv` 16행, `baseline_tree_predictions.csv` 51,072행.
- 완결성 검증: 4개 모델×4개 fold마다 3,192개 검증 예측이 있고 중복 key는 없으며 모든 예측은 유한 수다. 저장 MAE·RMSE는 예측값으로 재계산해 일치했다.
- 전체 가중 MAE: Random Forest 4.3585, HistGradientBoosting 5.4398, 전주 기준선 20.4743, 전일 기준선 38.9857.
- 제한: 이 결과는 S0-rolling 단일 입력 계약의 1-step 성능이다. day-ahead 결과와 직접 비교하지 않으며, 딥러닝·Chronos-2 결과도 아직 없다.
- 다음 조건: Phase 5는 동일 manifest·timestamp에서 LSTM, N-BEATS, TFT를 비교한다.
