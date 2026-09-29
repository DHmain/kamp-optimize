# Time Series 15m Phase 5 보고

- PyTorch CPU 2.14.0을 설치하고 동일 4 fold에서 LSTM, N-BEATS, Temporal Fusion Transformer를 실행했다.
- train-only 평균·표준편차 정규화, seed 20260929, batch 512, 3 epoch을 사용했다.
- 산출물: deep 지표 12행, 예측 38,304행, 파라미터 설정 JSON.
- 평균 MAE: LSTM 22.5069, N-BEATS 11.1957, TFT 10.7934.
- 제한: 3 epoch 소형 CPU 모델이며 내부 early stopping을 적용하지 않았다. 결과는 Phase 4 RF와 직접 우열 결론을 내리기 전의 비교 자료다.
