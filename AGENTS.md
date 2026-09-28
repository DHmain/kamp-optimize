# 프로젝트 작업 지침

## 목표

공장 전력 수요의 15분 단위 예측과 일일 피크 위험 분석을 재현 가능하게 구현한다.

## 시작 전 확인

- `docs/requirements.md`, `docs/conventions.md`, `.agents/context/domain.md`를 먼저 읽는다.
- 실험 설계와 모델링에서는 `official_guidebook_reconciliation.md`의 정의와 제약을 최우선으로 따른다.
- 원본 파일 `자원 최적화 AI 데이터셋.csv`와 `data/raw/`의 파일은 수정하지 않는다.

## 작업 규칙

- 구현 지침은 `.agents/skills/implement/SKILL.md`, 디버깅은 `debug/SKILL.md`, 검증은 `test/SKILL.md`를 따른다.
- 모든 전처리와 feature 생성은 재현 가능해야 하며, 난수 시드·입력 경로·제외 행 수를 기록한다.
- 시간 순서를 보존한 검증만 사용한다. 무작위 분할과 미래정보 누수는 금지한다.
- `공장인원`은 동시점 전력·생산량에서 파생된 누수 변수이므로 최종 모델 feature에서 제외한다.
- 생산량은 S0(엄격 배포 가능)와 S1(사전 확정 생산계획 가정)을 분리해 평가한다.
- 원본 데이터·가이드북을 변경하지 말고 산출물은 `reports/`, 실행 로그는 `logs/`에 남긴다.

## 완료 기준

- 변경 사항에 맞는 테스트 또는 검증 명령을 실행한다.
- 결과, 제한사항, 미검증 가정을 `logs/progress.md` 또는 보고서에 기록한다.
- 작업 완료 후 `tasks/current.md`를 갱신하고 완료 항목은 `tasks/done/`으로 옮긴다.
