# Time Series 15m Phase 3 평가

판정: 통과

평가 대상: time_series_15m Phase 3, 2026-09-29 17:35 KST

## 진행도와 방법 검토

설계서, 설정, fold manifest가 생성됐다. 4개 fold는 expanding 구조이며 검증 구간은 총 12,768개 window로 중복 없이 배정된다. 입력 window는 target보다 앞서고, 단절 window는 Phase 1에서 이미 제외됐다.

## 결과 의미

이 manifest는 기준선, RF, HGB와 이후 딥러닝 모델의 같은 표본 비교를 가능하게 한다. 아직 성능 결과는 없다.

## 원인 분석과 대안

관측 사실: 255일 데이터로 4개 검증 구간을 확보했다. 가설: 후반 fold의 계절·조업 변화는 모델 성능 분산을 키울 수 있다. Phase 4에서 fold별 지표와 전체 가중 평균을 함께 보고해야 한다.

## 다음 gate

Phase 4 진행 가능. 모든 모델은 이 manifest, 동일 S0 feature와 같은 예측 timestamp를 사용해야 한다.
