# Time Series 15m Phase 2

`$temporal-leakage-review`로 시점 t에서 t+1을 예측하는 feature 계약을 승인한다. S0-rolling은 과거 전력·달력·시간대·사전 확정 요금만 사용한다. 공장인원, 미래 전력, 미확인 생산량, 실측 날씨는 차단한다. 산출물은 `reports/time_series_15m/feature_availability.md`, `logs/phase_time_series_15m_2.md`다. 종료 평가는 누수와 가용 시점 근거를 확인한다.
