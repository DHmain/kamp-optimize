# Time Series 15m Phase 1

데이터 재감사와 15분 연속성 계약을 확정한다. `$data-audit`으로 원본 해시·스키마·시간 이상을 재확인하고, 96-slot 일자를 timestamp 시계열로 변환했을 때 단절과 제외 window 수를 기록한다. 산출물은 `reports/time_series_15m/data_validation.md`, `artifacts/configs/time_series_15m/data_manifest.json`, `logs/phase_time_series_15m_1.md`다. 종료 시 `experiment-evaluation-agent`가 방법 타당성과 다음 gate를 평가한다.
