# 개발 규칙

- Python 코드는 `src/` 아래에 두고, 테스트는 대응하는 `tests/`에 작성한다.
- 날짜와 시각은 원본 기준 시간대와 포맷을 보존한다.
- 파일·변수명은 영문 snake_case를 사용하고, 도메인 설명은 한국어로 작성할 수 있다.
- 원본 데이터를 덮어쓰지 않는다. 정제·파생 데이터는 별도 경로에 저장한다.
- 실험 결과에는 데이터 버전, 시드, 분할 기준, feature 목록, 지표를 기록한다.
- 성능 수치를 인과관계 또는 실제 배포 성능으로 과장하지 않는다.
- 실험별 결과는 섞지 않는다. 완료된 day-ahead 결과는 `reports/regression/`, 새 15분 시계열 결과는 `reports/time_series_15m/`에 저장한다.
- 기존 `src/main.py` day-ahead 실행은 `reports/regression/`만 갱신한다. `time_series_15m` 실행기는 별도 진입점으로 추가하며 기존 결과 경로를 사용하지 않는다.
- 새 시계열 설정과 fold manifest는 `artifacts/configs/time_series_15m/`, 예측 파일은 `artifacts/predictions/time_series_15m/`에 저장한다.
- 15분 window는 실제 timestamp가 연속될 때만 만들고, 입력의 마지막 시점은 target 시작보다 앞서야 한다.
