# Time Series 15m 실험 상태

## 현재 상태

- Phase 계획: Phase 1~7 작성 완료
- 실행 상태: Phase 5 딥러닝 모델 완료, Phase 6 시작 전
- Phase 1 결과: canonical 24,480개 슬롯 중 96→1 연속 window 24,192개를 승인했다. 시간 이상 일자 2개에 따른 단절을 가로지르는 192개 후보는 제외했다.
- 기존 day-ahead 결과는 `reports/regression/`에 보존하며 비교·산출물을 섞지 않는다.

## 다음 gate

- 4개 expanding fold는 11,424개 초기 학습 window와 fold당 3,192개 검증 window로 고정됐다.
- Phase 4는 4개 모델·4개 fold·51,072개 예측의 완결성과 지표 재계산을 확인했다. S0-rolling 1-step 가중 MAE는 RF 4.3585, HGB 5.4398, 전주 20.4743, 전일 38.9857이다.
- Phase 5는 동일 fold에서 LSTM·N-BEATS·TFT를 실행했다. 고정 3 epoch CPU 실행의 평균 MAE는 22.5069, 11.1957, 10.7934이다.
- `time_series_15m` Phase 6에서 Chronos-2 zero-shot 보조실험을 검토한다.
