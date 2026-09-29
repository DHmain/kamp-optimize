# 자원 최적화 AI 데이터셋

공장 전력 수요의 15분 단위 예측과 일일 피크 위험 분석을 위한 실험 프로젝트입니다.

현재 실험은 서로 다른 예측 계약으로 분리합니다.

- `day-ahead`: 목표일 00:00에 다음 날 96개 15분 슬롯을 예측한 기존 회귀 실험. 결과는 `reports/regression/`에 보관합니다.
- `time_series_15m`: 매 15분 시점의 과거 관측열로 다음 슬롯을 예측할 새 시계열 AI 실험. 아직 모델 학습 전이며 계약은 `docs/time_series_15m_experiment.md`를 따릅니다.

## 시작하기

```powershell
.\scripts\setup.ps1
.\scripts\run.ps1
.\scripts\test.ps1
```

원본 데이터와 공식 정의는 각각 `자원 최적화 AI 데이터셋.csv` 및
`official_guidebook_reconciliation.md`를 기준으로 합니다. 상세 요구사항은
`docs/requirements.md`를 확인하세요.

## 디렉터리 안내

- `src/`: API, 서비스, 모델, 공통 유틸리티. `services/sequence_data.py`는 15분 연속 window를, `models/lstm_regressor.py`는 향후 LSTM 모델 위치를 정의합니다.
- `tests/`: 자동화된 검증 코드
- `docs/`: 요구사항·아키텍처·개발 규칙. 새 시계열 실험은 `time_series_15m_experiment.md`를 반드시 참조합니다.
- `reports/regression/`: 완료된 day-ahead 회귀 실험 결과
- `reports/time_series_15m/`: 새 15분 시계열 실험 결과 저장 위치
- `artifacts/configs/time_series_15m/`: 새 실험의 실행 설정과 fold manifest 저장 위치
- `tasks/`: 백로그와 현재 작업
- `logs/`: 진행 현황과 버그 기록
- `.agents/`: Codex 작업 맥락과 재사용 작업 지침
