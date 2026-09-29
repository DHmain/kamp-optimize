# Time Series 15m Phase 5

동일 계약에서 작은 LSTM, N-BEATS, Temporal Fusion Transformer를 실행한다. 모든 정규화·early stopping·튜닝은 fold train 경계 안에 둔다. seed, 파라미터 수, 학습 설정, fold별 예측을 기록한다. GPU 또는 의존성 문제는 대체 결과를 만들지 않고 기록한다. 산출물은 deep model 지표·예측·파라미터와 `logs/phase_time_series_15m_5.md`다.
