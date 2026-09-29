# Time Series 15m Phase 1 보고

- 완료 시각: 2026-09-29 17:35 KST
- 목적: 원본 불변 조건에서 15분 timestamp 연속성과 96→1 입력 window 계약을 재감사했다.
- 입력: `data/raw/okm_augumented_2021.csv`.
- 변경: `src/services/time_series_audit.py`, `tests/test_time_series_audit.py`를 추가하고 기존 sequence 테스트의 import 경로를 보완했다.
- 실행: `PYTHONPATH=src` 환경에서 `write_time_series_audit`와 관련 pytest를 실행했다.
- 결과: SHA-256은 `8f7af2e49366c93e1d6f5fdef4b5e350066c1792ac463c2c2886e370f4674830`, 원본은 6,168행·18열, canonical은 255일·24,480 슬롯이다. 시간 이상 일자 `20210713`, `20210715`의 48행을 제외했다.
- 연속성: 실제 timestamp 단절 2개가 있으며, 96-step 입력·1-step target 후보 24,384개 중 192개를 제외해 24,192개만 사용한다.
- 검증: `tests/test_time_series_audit.py`, `tests/test_sequence_data.py` 4건 통과.
- 한계: 이 phase는 데이터 계약만 검증했으며 feature 승인·fold·모델 성능은 아직 평가하지 않았다.
- 다음 조건: Phase 2에서 시점 t의 feature 가용성과 누수 차단을 승인해야 한다.
