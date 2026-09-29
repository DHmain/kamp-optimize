# 시계열 전력 예측 실험: Agent · Tool · Skill · Context · Architecture 설계

## 1. 목적과 설계 범위

이 문서는 `official_guidebook_reconciliation.md`를 최우선 근거로 하여, 다음 날 96개 15분 구간 최대수요전력을 예측하고 일일 피크 위험을 산출하는 실험을 **재현 가능하고 누수 없이** 수행하기 위한 Codex 작업 체계를 정의한다. 새 `time_series_15m` 롤링 예측은 별도 계약이며 `docs/time_series_15m_experiment.md`를 함께 따른다.

이 문서는 모델 성능을 보장하지 않는다. 데이터의 실제 컬럼, ERP 생산계획의 확정 시각, 기상 예보의 발행 시각은 실행 단계에서 검증해야 하며, 확인되지 않은 항목은 항상 `검증 필요`로 기록한다.

## 2. 변경 불가 원칙

1. 원본 CSV의 관찰값과 시간 구조가 모든 가설보다 우선한다.
2. `15분`, `30분`, `45분`, `60분` 전력값은 같은 시간 안의 서로 다른 15분 구간 최대수요전력이며 누적값이 아니다.
3. `L(d,h)`는 네 구간의 평균, `P_hour(d,h)`는 네 구간의 최댓값, `P_day(d)`는 하루 96개 구간의 최댓값이다. `P_hour`, `P_day`는 파생값이다.
4. 목표일 00:00 이후에 확정되는 데이터는 feature로 사용하지 않는다.
5. `공장인원`은 최종 배포 feature에서 제외한다. 누수 진단 ablation에서만 사용한다.
6. 기상 관측값은 S0/S1에서 제외한다. 예보 발행시각이 입증될 때만 S2 후보로 다룬다.
7. S0(엄격 배포 가능)와 S1(생산계획 사전 확정 가정)은 학습·평가·보고를 분리한다.
8. 시간 이상값은 임의로 복원하지 않으며, 제외 또는 정제 규칙과 영향 행 수를 기록한다.

## 3. 전체 아키텍처

```text
                 ┌────────────────────────────┐
                 │ 실험 오케스트레이터         │
                 │ 범위·게이트·산출물 관리     │
                 └─────────────┬──────────────┘
                               │
       ┌───────────────────────┼────────────────────────┐
       ▼                       ▼                        ▼
데이터 감사 Agent        누수·시점 Guardian       실험 설계 Agent
스키마/품질 보고          feature 허용 판정         S0/S1·분할·지표
       │                       │                        │
       └───────────────┬───────┴──────────────┬─────────┘
                       ▼                      ▼
              feature 파이프라인        모델·평가 파이프라인
              fold 내부에서 fit          baseline/RF/HGB/보정
                       │                      │
                       └──────────┬───────────┘
                                  ▼
                       재현성·보고 Agent
              성능표/ablation/한계/배포 범위
```

각 Agent는 독립적인 결론을 내리는 역할이 아니라, 명시된 입력과 산출물을 만들어 다음 게이트에 전달하는 역할이다. 오케스트레이터만 실행 순서와 최종 산출물의 완결성을 판단한다.

## 4. Agent 설계

| Agent | 핵심 책임 | 입력 | 필수 산출물 | 금지 또는 중단 조건 |
|---|---|---|---|---|
| `experiment-orchestrator` | 작업 순서, 게이트, 산출물 추적 | 프롬프트, `tasks/current.md` | 실행 계획, 산출물 체크리스트 | 데이터 검증 전 모델 학습을 승인하지 않음 |
| `data-auditor` | CSV와 가이드북 대조, 품질 점검 | 원본 CSV, 가이드북 | `reports/data_validation.md`, 스키마 표 | 컬럼 의미를 추정하지 않음 |
| `temporal-guardian` | 기준시점과 누수 검토 | 컬럼 사전, feature 명세 | `reports/feature_availability.md` | 미래 정보 또는 동시점 정답 파생 feature 발견 시 차단 |
| `scenario-designer` | S0/S1 feature와 walk-forward 설계 | 감사·누수 보고 | `reports/experiment_design.md` | 생산계획 확정시각 미확인 상태에서 S1을 배포 모델로 표기하지 않음 |
| `feature-engineer` | fold 내부 feature 생성과 데이터 파이프라인 | 승인된 feature 명세 | `src/services/features.py`, feature manifest | 전체 데이터에서 통계량을 먼저 fit하지 않음 |
| `model-runner` | baseline, RF, HGB, soft voting, daily peak ablation 학습 | fold 데이터, 파라미터 범위 | 예측 파일, 모델별 실행 메타데이터 | random split, 누수 변수를 기본 feature에 포함하지 않음 |
| `evaluator` | 회귀·분류·우선순위·coverage 측정 | fold별 예측, 학습 기준 임계값 | fold/전체 지표표, confusion matrix | fold 밖에서 Q95 또는 calibration을 계산하지 않음 |
| `reporter-reproducibility` | 최종 보고·실행 재현성 | 전 단계 산출물 | 최종 요약, 실행 명령, 한계 표 | S1 결과를 실제 배포 성능으로 단정하지 않음 |

### Agent 실행 순서와 승인 게이트

1. **G0: 컨텍스트 로드** — 오케스트레이터가 가이드북, 요구사항, 현재 작업을 읽는다.
2. **G1: 데이터 실재성 확인** — 데이터 감사 Agent가 CSV 컬럼·행 수·날짜 범위·결측·중복·시간 이상을 보고한다. 이 보고서 없이는 feature를 확정하지 않는다.
3. **G2: 시간적 가용성 승인** — Guardian이 각 feature를 S0, S1, S2, 제외 중 하나로 판정한다.
4. **G3: 설계 승인** — Scenario Designer가 분할 방식, fold별 fit 규칙, 지표와 비교군을 고정한다.
5. **G4: 구현·실행** — Feature Engineer와 Model Runner가 승인된 명세만 구현한다.
6. **G5: 평가·보고** — Evaluator가 결과를 검증하고 Reporter가 배포 가능 범위와 한계를 명시한다.

## 5. Tool 설계

| Tool 범주 | 용도 | 입력/출력 계약 | 안전 규칙 |
|---|---|---|---|
| 파일 탐색·읽기 | 원본·문서·코드 확인 | 입력: 경로, 출력: 메타데이터 또는 내용 | 원본 CSV 및 가이드북은 읽기 전용 |
| 데이터 검증 러너 | 스키마, 결측, 중복, 시간 범위 검사 | 입력: CSV, 출력: JSON/Markdown 검증 결과 | 정제 전 원본 통계와 정제 후 통계를 분리 |
| 실험 러너 | 단일 시나리오·fold·모델 실행 | 입력: 설정 파일, 출력: 예측·지표·메타데이터 | 설정과 seed를 파일로 남김 |
| 테스트 러너 | 단위·통합·누수 회귀 테스트 | 입력: 테스트 경로, 출력: pass/fail | 실패를 묵살하거나 결과 파일을 덮어쓰지 않음 |
| 시각화 도구 | 잔차, 피크, coverage 확인 | 입력: 예측/실측, 출력: 보고서 그림 | 그래프만으로 인과 결론을 내리지 않음 |
| 작업 추적 도구 | 작업 상태·버그·결정 기록 | 입력: 작업/결정, 출력: Markdown 로그 | 결과가 없는 완료 표시는 금지 |

### 권장 실행 도구 조합

- Python: `pandas`, `numpy`, `scikit-learn`, `pytest`, `joblib`.
- 데이터 계약: `pandera` 또는 명시적 검증 함수.
- 실험 설정: YAML 또는 JSON 한 파일당 한 시나리오·한 실행 목적.
- 결과 저장: CSV/Parquet 예측 파일 + JSON 메타데이터 + Markdown 요약.
- 시각화: `matplotlib` 또는 `seaborn`; 보고서에서 데이터·fold·모델을 항상 표기.

## 6. Skill 설계

현재 `.agents/skills/`의 작업 지침을 다음과 같이 확장한다. 이 경로는 프로젝트 작업 규약의 저장소이며, Codex가 자동 스킬로 인식해야 하는 배포 단위는 별도 플러그인 또는 사용자 스킬 경로에 등록한다.

| Skill | 위치 | 발동 시점 | 수행 내용 | 완료 조건 |
|---|---|---|---|---|
| `implement` | `.agents/skills/implement/SKILL.md` | 코드·파이프라인 구현 | 최소 변경, 경로·시드·테스트 반영 | 관련 테스트와 진행 로그 완료 |
| `debug` | `.agents/skills/debug/SKILL.md` | 실패·오류 분석 | 재현, 원인 격리, 회귀 검증 | 버그 기록과 재현 절차 완료 |
| `test` | `.agents/skills/test/SKILL.md` | 검증 코드 작성·실행 | 스키마·시간 순서·누수·출력 검증 | 결정적 테스트 통과 |
| `data-audit` | 향후 추가: `.agents/skills/data-audit/SKILL.md` | G1 | CSV/가이드북 대조와 품질 보고 | 검증 필요 항목이 명시된 감사 보고 |
| `temporal-leakage-review` | 향후 추가: `.agents/skills/temporal-leakage-review/SKILL.md` | G2, 모델 변경 시 | as-of 시점과 feature 가용성 판정 | feature 허용표와 차단 근거 |
| `walk-forward-evaluation` | 향후 추가: `.agents/skills/walk-forward-evaluation/SKILL.md` | G3~G5 | fold 설계, fit 경계, 지표 계산 | fold별/전체 결과와 재현 설정 |
| `experiment-reporting` | 향후 추가: `.agents/skills/experiment-reporting/SKILL.md` | G5 | 표·한계·배포 가능 범위 작성 | S0/S1 구분과 추정 금지 준수 |

## 7. Context 설계와 우선순위

Codex에는 아래 순서로 컨텍스트를 제공한다. 상위 항목과 충돌할 때는 더 신뢰할 수 있는 사실 근거를 우선하고, 불명확하면 실행을 멈추고 `검증 필요`로 남긴다.

1. `official_guidebook_reconciliation.md`: 도메인 정의, 검증 결과, 제외 규칙의 최우선 근거.
2. 원본 CSV와 `reports/data_validation.md`: 실제 컬럼과 관측 가능한 사실의 근거.
3. `AGENTS.md`: 프로젝트 공통 작업·안전 규칙.
4. `docs/requirements.md`, `docs/architecture.md`, `docs/conventions.md`: 구현 범위와 코드 규약.
5. `.agents/context/domain.md`: 압축된 도메인 요약. 원문과 충돌하면 원문을 따른다.
6. `tasks/current.md`: 현재 작업의 목표·수용 기준·검증 명령.
7. `reports/feature_availability.md`, `reports/experiment_design.md`: 승인된 실험 계약.
8. `.agents/skills/*/SKILL.md`: 작업 유형별 실행 절차.

### 컨텍스트 최소 패키지

| 작업 | 반드시 읽을 파일 |
|---|---|
| 데이터 검증 | 가이드북, 원본 CSV, `AGENTS.md`, `data-audit` 지침 |
| feature 구현 | 가이드북, 검증 보고, 가용성 표, 설계서, 구현 지침 |
| 모델 학습 | 설계서, 설정 파일, 가용성 표, 평가 지침 |
| 보고서 작성 | 모든 검증·평가 결과, 보고 지침 |

## 8. 데이터·모델 파이프라인 계약

```text
raw CSV
  -> schema_and_quality_report
  -> canonical_time_index
  -> fold splitter
  -> [fold train only] cleaner -> feature transformer -> threshold/calibrator fit
  -> [fold validation] transform -> 96-slot forecast / P_day risk probability
  -> metrics -> aggregate tables and report
```

### 입력·출력 명세

| 단계 | 입력 | 출력 | 필수 메타데이터 |
|---|---|---|---|
| 데이터 감사 | 원본 CSV | 검증 보고, canonical dataset | 파일 해시, 행 수, 컬럼, 제외 후보 |
| Feature | fold train/validation, S0 또는 S1 명세 | `X_train`, `X_valid`, target | feature 목록, as-of 판정, 결측 처리 |
| 15분 회귀 | feature, `p(d,h,q)` | 96-slot 예측 | 모델명, 파라미터, seed, fold |
| 피크 분류 | 훈련 `P_day`, feature | `Pr(P_day>T)` | 훈련 fold의 `T=Q95(P_day)` |
| 우선순위 | 96-slot 예측 또는 위험 점수 | 상위 K개 시간 블록 | K, 블록 정의, set-hit@K |
| 불확실성 | calibration 또는 예측구간 | coverage 결과 | 방법, 학습 구간, 명목 coverage |

### 모델 포트폴리오

| 구분 | 모델 | 목적 |
|---|---|---|
| 기준선 | 전주 동일 15분 구간, seasonal naive | AI 모델의 최소 비교 기준 |
| 회귀 | Random Forest, HistGradientBoosting | 96개 15분 구간 예측 |
| 결합 | 확률 보정 RF-HGB soft voting | 피크 위험 확률 비교 |
| 보조 ablation | direct daily peak regressor | 직접 피크 접근법 검증 |
| 누수 진단 | 공장인원 포함 변형 | 성능 증가와 제외 사유 검증, 배포 금지 |

## 9. 검증 설계

### Walk-forward 규칙

- 시간 순서만 사용하는 expanding-window 또는 rolling-window fold를 사용한다.
- 각 fold의 전처리 통계량, 인코더, 결측 대치값, `Q95` 임계값, 확률 보정기는 훈련 구간에서만 fit한다.
- validation/test 기간의 피처 생성에는 목표일 00:00 이전의 정보만 전달한다.
- 날짜 경계, 96개 slot 완전성, 시간 이상 행 처리 결과를 fold마다 점검한다.

### 필수 지표

| 과제 | 지표 |
|---|---|
| 15분 전력 회귀 | MAE, RMSE |
| 일일 피크 `P_day` | MAE, RMSE |
| `P_day > Q95` 위험 분류 | F1, precision, recall, PR-AUC, confusion matrix |
| 피크 확인 우선순위 | set-hit@K |
| 불확실성 | 명목 coverage 대비 실제 coverage, calibration 결과 |

## 10. 결과물과 저장 구조

```text
reports/
├─ data_validation.md
├─ feature_availability.md
├─ experiment_design.md
├─ metrics_by_fold.csv
├─ model_comparison.csv
├─ leakage_ablation.csv
├─ uncertainty_coverage.csv
└─ final_summary.md

data/
├─ raw/                       # 원본 불변 복사본 또는 원본 참조
└─ processed/                 # canonical dataset, fold manifest

artifacts/
├─ configs/                   # 실행한 설정의 스냅샷
├─ predictions/               # fold/모델별 예측
└─ models/                    # 필요 시 직렬화 모델
```

`final_summary.md`에는 S0와 S1 성능을 분리하고, 생산계획 확정시각과 기상 예보 발행시각의 미확인 상태를 반드시 제한사항으로 표기한다.

### 10.1 15분 롤링 시계열 트랙

`time_series_15m`은 과거 관측열로 다음 15분 슬롯을 예측하며, day-ahead와 다른 실험이다. 연속 timestamp 검증, 입력 window와 target의 분리, 시간순 fold를 별도 검증한다. 결과는 `reports/time_series_15m/`, 실행 설정과 fold manifest는 `artifacts/configs/time_series_15m/`, 예측은 `artifacts/predictions/time_series_15m/`에 저장한다. 기존 결과는 `reports/regression/`에 보존한다.

## 11. 구현 순서

1. `data-auditor`가 실제 CSV의 컬럼·형식·시간 이상을 확인하고 `reports/data_validation.md`를 작성한다.
2. `temporal-guardian`이 실제 컬럼을 기준으로 S0/S1/제외 feature 표를 작성한다.
3. `scenario-designer`가 target, fold, 기준선, 탐색 범위, 지표를 `reports/experiment_design.md`에 고정한다.
4. canonical time index와 단위 테스트를 먼저 구현한다.
5. seasonal naive 기준선을 실행하여 저장 형식과 평가 파이프라인을 검증한다.
6. RF, HGB, soft voting, direct daily peak ablation을 동일 fold에서 실행한다.
7. 공장인원 누수 ablation은 분리 실행하고 배포 모델 표에서 제외한다.
8. Evaluator와 Reporter가 최종 표·한계·재현 명령을 완성한다.

## 12. 완료 수용 기준

- [ ] 가이드북과 실제 CSV의 대조 결과가 있고, 불명확한 사실은 `검증 필요`로 표기했다.
- [ ] S0/S1 feature 목록, 제외 사유, 기준시점이 문서화됐다.
- [ ] 모든 fold에서 fit 경계가 보장되고, random split을 사용하지 않았다.
- [ ] 기준선, RF, HGB, soft voting, direct peak ablation 결과가 같은 평가 규약으로 비교됐다.
- [ ] 회귀·분류·set-hit@K·coverage 결과가 fold별 및 전체로 저장됐다.
- [ ] 공장인원 포함 결과는 누수 진단 표에만 존재한다.
- [ ] seed, 설정, 데이터 처리, 제외 행 수, 임계값이 기록됐다.
- [ ] S1과 S2의 가정·배포 불가 가능성이 최종 보고서에 명확히 쓰였다.
