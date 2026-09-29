# Time Series 15m Phase 2 보고

- 완료 시각: 2026-09-29 17:35 KST
- 목적: 시점 t에서 t+1을 예측하는 S0-rolling feature 가용성과 누수 차단 규칙을 승인했다.
- 입력: Phase 1 데이터 검증 보고서, 원본 열 정의, 공식 가이드북.
- 변경 파일: `reports/time_series_15m/feature_availability.md`.
- 결과: 과거 96-slot 전력열, 달력·시간대, 사전 확정 요금만 S0-rolling 입력으로 승인했다.
- 차단: 공장인원, 미래 전력, 평균·P_hour·P_day, 미확인 생산량, 실측 날씨.
- 한계: 생산량의 ERP 시각과 기상 발행 시각이 없어 S1과 기상 확장 입력은 보류한다.
- 다음 조건: Phase 3에서 동일 S0-rolling 계약의 시간순 fold와 train-only 적합 경계를 고정한다.
