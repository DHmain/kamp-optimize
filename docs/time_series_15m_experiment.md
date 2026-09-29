# 15분 롤링 시계열 AI 실험 계약

## 목적과 기존 실험의 분리

이 실험은 시점 `t`에 이미 관측된 정보만으로 다음 15분 슬롯 `t+1`의 최대수요전력을 예측한다. 기존 `day-ahead` 실험은 목표일 00:00에 다음 날 96개 슬롯을 예측하므로, 정보 집합·예측 지평·성능표를 서로 섞거나 직접 비교하지 않는다.

## 데이터와 입력 규칙

- 원본의 `15분`, `30분`, `45분`, `60분`은 한 시간 안의 순차적인 네 15분 최대수요전력이다.
- 기본 입력창은 직전 96개 슬롯(24시간)이며, 입력은 target 시작 전까지만 포함한다.
- 확정된 달력·시간대·요금은 추가 입력 후보이다.
- `공장인원`, 미래 전력, 확정 시각을 입증하지 못한 생산량, 실측 날씨는 입력에서 제외한다.
- 시간 이상 일자와 그로 인해 끊긴 15분 연속 구간을 임의 복원하거나 window가 가로질러서는 안 된다.

## 검증과 산출물

- expanding 또는 rolling walk-forward만 사용한다. 무작위 분할은 금지한다.
- scaler, 결측 처리, early stopping 기준, feature 통계는 매 fold 학습 구간에서만 적합한다.
- 계절 나이브·전일 동일 슬롯·전주 동일 슬롯을 LSTM 또는 GRU와 동일한 fold에서 비교한다.
- 필수 지표는 15분 슬롯 MAE·RMSE, 피크 구간 MAE, 예측 지평별 오차다. 피크 경보를 추가하면 기준시점에 맞는 임계값과 precision·recall을 별도 보고한다.
- 실행 결과는 `reports/time_series_15m/`, 설정과 fold manifest는 `artifacts/configs/time_series_15m/`, 예측은 `artifacts/predictions/time_series_15m/`에 저장한다.

## 구현 순서

1. `src/services/sequence_data.py`로 timestamp와 연속 15분 window를 생성한다.
2. `time_series_15m` feature 가용성 표와 fold manifest를 작성한다.
3. 기준선부터 실행한 후 작은 LSTM 또는 GRU를 추가한다.
4. 모델·파라미터·시드·입력창·예측지평·제외 window 수를 함께 기록한다.

이 문서는 설계 계약이다. 아직 LSTM/GRU를 학습하거나 성능을 주장하지 않는다.
