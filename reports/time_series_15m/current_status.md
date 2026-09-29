# Time Series 15m 실험 상태

## 현재 상태

- Phase 계획: Phase 1~7 작성 완료
- 실행 상태: Phase 1 데이터 재감사 시작 전
- 기존 day-ahead 결과는 `reports/regression/`에 보존하며 비교·산출물을 섞지 않는다.

## 다음 gate

- `time_series_15m` Phase 1에서 원본 데이터 감사, 15분 timestamp 연속성, 제외 window 수를 재검증한다.
- 모델 학습과 feature 승인은 Phase 1~3 산출물과 평가 판정 이후에만 진행한다.
