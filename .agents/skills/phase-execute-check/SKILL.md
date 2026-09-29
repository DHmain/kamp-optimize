---
name: phase-execute-check
description: phase 실행 전에 진행 가능 여부를 판정할 때 현재 상태와 진행 기록을 대조하는 스킬이다.
---

# phase 실행 전 점검

사용자가 특정 phase의 실행 또는 시작을 요청했을 때, 실행 작업보다 먼저 이 점검을 한다. 목적은 이미 끝난 gate를 다시 실행하거나 선행 산출물 없이 다음 phase를 시작하는 일을 막는 것이다.

## 입력 확인

1. 요청에서 실험 트랙과 대상 phase 번호를 확인한다. 트랙이 없으면 기존 day-ahead와 `time_series_15m` 중 대상을 물어본다.
2. day-ahead는 `phase/phase<번호>.md`와 `reports/regression/current_status.md`, `time_series_15m`은 `phase/time_series_15m_phase<번호>.md`와 `reports/time_series_15m/`의 최신 상태 기록을 읽는다. 두 트랙 모두 `logs/progress.md`를 읽는다.
3. 대상 phase가 요구하는 직접 선행 산출물이 있으면 그 파일도 읽는다. 예를 들어 feature 승인에는 `reports/data_validation.md`, walk-forward 설계에는 `reports/feature_availability.md`를 확인한다.

## 판정 기준

아래를 모두 만족하면 `진행 가능`으로 판정한다.

- 대상 트랙의 phase 문서가 있고, 그 문서의 목적과 실행 항목이 현재 요청과 맞는다.
- `logs/progress.md`와 `reports/current_status.md`가 선행 phase 완료 여부와 남은 작업에서 서로 어긋나지 않는다.
- 대상 phase에 필요한 선행 산출물이 존재하고, 내용이 현재 원본·시나리오·제외 규칙과 맞는다.
- 현재 상태에 대상 phase의 실행을 막는 미해결 오류나 누락이 없다.

다음 중 하나라도 있으면 `진행 보류`로 판정한다.

- 선행 phase 또는 필수 산출물이 없거나, 두 상태 문서의 기록이 서로 다르다.
- 시간 누수 차단, S0/S1 분리, 시간 이상 일자 제외 규칙을 지킬 수 없다.
- 현재 상태가 필요한 실행 환경·입력 데이터·승인을 명시적으로 부족하다고 기록한다.
- 대상 phase의 결과가 이미 완료됐는데 같은 실행을 다시 요청했으며, 재실행 목적이나 범위가 제시되지 않았다.

ERP 생산계획 확정 시각과 기상 예보 발행 시각의 `검증 필요` 표시는 S1 또는 S2의 조건부 해석 제한이다. 이것만으로 S0 또는 해당 phase 전체를 자동 보류하지 않는다.

## phase별 최소 gate

| 대상 | 시작 전 확인할 상태 |
| --- | --- |
| Phase 1 | 원본 경로가 있고, 원본은 읽기 전용으로 다룰 수 있음 |
| Phase 2 | `reports/data_validation.md`가 있고 시간 이상 일자·공장인원 제외 근거가 기록됨 |
| Phase 3 | `reports/data_validation.md`, `reports/feature_availability.md`가 있고 S0/S1이 분리됨 |
| Phase 4 | `reports/experiment_design.md`와 fold manifest가 있으며 fold 경계가 시간 순서임 |
| Phase 5 | fold별 예측과 지표 파일이 있으며 S0/S1 결과가 분리됨 |
| Phase 6 | 감사·feature·설계 보고서와 fold manifest, 지표·예측·누수 진단 결과가 모두 있음 |

## 결과 형식

읽기 전용으로 아래 형식의 짧은 점검 결과를 먼저 제시한다.

```text
판정: 진행 가능 | 진행 보류
대상: <실험트랙> Phase <번호>
근거: <상태 문서와 산출물의 확인 결과>
다음 행동: <실행 가능 항목 또는 먼저 해결할 가장 작은 항목>
```

이 스킬은 phase 실행, 파일 수정, 데이터 변경, 재실행을 자동으로 수행하지 않는다. `진행 보류`일 때는 보류 근거와 필요한 최소 조치만 제시하고 사용자 지시를 기다린다. `진행 가능`일 때도 실제 실행의 권한은 별도 요청의 범위에 따른다.
