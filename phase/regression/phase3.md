# Phase 3 — canonical 일자열·walk-forward 평가 계약

## 목적

실험의 비교 단위를 day-ahead 날짜로 정하고, 시간순 expanding fold와 fold 내부 적합 규칙을 고정한다. 이 단계가 끝나야 모델 학습을 허용한다.

## 설계

- 24시간·96슬롯이 완전한 유효 일자만 canonical 일자열에 넣는다.
- 시간 이상 일자와 그것을 lag 원천으로 참조할 목표일을 공통 규칙으로 제외한다.
- expanding-window fold를 사용한다. 현재 구현의 최소 학습일수, 4개 fold, seed `20260929`는 실행 전 `reports/experiment_design.md`와 fold manifest에서 확인한다.
- 같은 fold·같은 validation 날짜·같은 제외 규칙으로 S0와 S1 및 모든 비교 모델을 평가한다.

## fold 내부 규칙

| 항목 | 허용 적합 범위 |
|---|---|
| 결측 처리·변환·인코딩·이상치 기준 | 해당 fold의 학습 구간만 |
| `T = Q95(P_day)` 위험 임계값 | 해당 fold의 학습 일자만 |
| 확률 보정·잔차 기반 예측구간 | 해당 fold의 학습 구간 내 시간순 내부 분할만 |
| validation feature | 해당 목표일 00:00 이전에 이용 가능한 승인 feature만 |

## 실행과 산출물

1. canonical 날짜 목록과 각 fold의 학습·검증 시작/종료일, 일수, 제외 사유를 manifest로 저장한다.
2. `reports/experiment_design.md`에 target, 시나리오, fold 경계, seed, feature 목록, 모델별 탐색 범위, 지표를 고정한다.
3. 날짜 경계·96슬롯 완전성·학습/검증 시간 역전·제외일 lag 참조를 테스트한다.

## 통과 기준

- random split 또는 전체 데이터 사전 적합이 없다.
- 모든 fold에서 train 종료일이 validation 시작일보다 앞선다.
- manifest가 없거나 fold별 제외 행 수가 기록되지 않으면 Phase 4로 진행하지 않는다.

## 실행 기록 (2026-09-29)

- `.venv\\Scripts\\python.exe src/main.py --plan-only`로 모델 학습 없이 `reports/experiment_design.md`와 `artifacts/configs/fold_manifest.json`을 생성했다.
- canonical 유효 일자 255개를 첫 120일 학습과 4개 expanding 검증 fold(34일, 34일, 34일, 33일)로 구성했다. 검증 구간은 첫 학습 구간 이후의 유효 일자를 빠짐없이 한 번씩 포함한다.
- 시간 이상 2일·48행은 manifest에 기록했고, 컴파일과 3개 회귀 테스트를 통과했다.
