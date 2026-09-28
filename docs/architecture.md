# 아키텍처

```text
원본 CSV -> 데이터 검증/정제 -> 시간순 feature 생성 -> walk-forward 학습/평가
         -> 15분 전력 예측 + 일일 피크 위험 분류 -> reports/ 및 logs/
```

- `src/services/`: 데이터 로드, 정제, feature 생성, 실험 orchestration
- `src/models/`: baseline, 회귀, 분류, 확률 보정 모델
- `src/api/`: 외부 호출 인터페이스가 필요해질 때 사용하는 계층
- `src/utils/`: 설정, 경로, 공통 검증 로직
- `tests/`: 시간 누수, 데이터 스키마, 핵심 지표 검증

모델과 데이터 처리의 책임을 분리하고, 학습 구간에서 계산한 통계량을 검증 구간에 재사용한다.
