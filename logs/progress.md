# 진행 현황

## 2026-09-29

- 실험 지도 계획을 `phase/phase1.md`부터 `phase/phase6.md`까지 작성했다. 단계는 데이터 계약 재검증, S0/S1 가용성 승인, walk-forward 계약, 모델 실행, 피크·누수 평가, 재현성 보고 순서다.
- 이 계획은 아직 모델 실행 결과가 아니라 실행 게이트다. ERP 생산계획 확정 시각과 기상 예보 발행 시각은 계속 `검증 필요`이며, S1·S2 배포 주장은 보류한다.

- Codex 협업을 위한 프로젝트 기본 구조를 초기화했다.
- `ML_EXPERIMENT_AGENT_ARCHITECTURE.md`의 스킬 설계에 따라 `data-audit`, `temporal-leakage-review`, `walk-forward-evaluation`, `experiment-reporting`을 `.agents/skills/`에 추가했다.
- 각 스킬은 각각 데이터 감사, 시간 가용성 및 누수 판정, 시간순 fold 평가, 재현성 보고 역할을 지원한다.
- `skill-validator` 절차로 경로, 케밥 표기 이름, YAML 앞부분, 한국어 본문, 빈 본문·임시 문구, 기본·확장 한자 범위, 생성 근거 문서 요구 반영을 검사했고 네 스킬 모두 통과했다.
- 제한사항: ERP 생산계획 등록 시각과 기상 예보 발행 시각은 제공 자료로 확인되지 않았으므로 스킬에도 `검증 필요` 조건으로 남겼다.
- 현재 실험 구현 상태를 `reports/current_status.md`에 기록했다. 데이터 감사와 day-ahead walk-forward 코드, 로컬 `.venv` 및 의존성 설치는 완료했으나, 컴파일·감사 재실행과 전체 모델 학습은 사용자 중단으로 아직 완료되지 않았다.
- 미생성 산출물: `reports/feature_availability.md`, `reports/experiment_design.md`, fold별 지표·모델 비교·누수 ablation·최종 요약, fold manifest. 성능 또는 배포 가능성에 대한 결론은 기록하지 않았다.
