# Time Series 15m Phase 5 평가

판정: 조건부 통과

동일 fold와 train-only 정규화로 세 딥러닝 모델을 실행했다. 다만 3 epoch의 CPU 제한 실행이며 early stopping 없이 고정 epoch을 사용했다. 평균 MAE는 LSTM 22.5069, N-BEATS 11.1957, TFT 10.7934으로 Phase 4 RF 4.3585보다 높다. 현재 관측만으로 딥러닝 부적합을 단정하지 않으며, 제한된 튜닝·학습 횟수와 255일 표본 규모가 가능한 원인이다. Phase 6 zero-shot 보조실험은 가능하나 최종 보고에서 이 제약을 명시해야 한다.
