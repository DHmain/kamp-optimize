# 진행 현황

## 2026-09-29

- time_series_15m Phase 5 완료: CPU PyTorch로 동일 4 fold에서 LSTM·N-BEATS·TFT를 실행했다. 평균 MAE는 22.5069, 11.1957, 10.7934이며, 고정 3 epoch·early stopping 미적용의 제한으로 조건부 해석한다.

- time_series_15m Phase 4 완료: 기존 산출물을 재실행하지 않고 검증했다. 16개 모델·fold 지표와 51,072개 예측은 완결됐고 지표 재계산도 일치했다. S0-rolling 1-step 가중 MAE는 RF 4.3585, HGB 5.4398, 전주 20.4743, 전일 38.9857이다.
- `experiment-evaluation-agent` 판정은 통과다. 이 결과는 단일 S0-rolling 1-step 계약에 한정되며, 다음 Phase에서 딥러닝 모델을 동일 fold로 비교한다.

- time_series_15m Phase 3 완료: 96→1 S0-rolling을 11,424개 초기 학습 window와 3,192개씩 4개 expanding 검증 fold로 고정했다. 총 12,768개가 out-of-fold 검증에 배정됐다.
- `experiment-evaluation-agent` 판정은 통과다. 모델 성능은 아직 없으며 Phase 4부터 동일 manifest에서 기준선·RF·HGB를 비교한다.

- time_series_15m Phase 2 완료: S0-rolling은 과거 전력·달력·시간대·사전 확정 요금만 승인했다. 공장인원, 미래 전력·파생값, 미확인 생산량, 실측 날씨는 차단 또는 보류했다.
- `experiment-evaluation-agent` 판정은 통과다. Phase 3에서 동일 S0 계약의 fold와 train-only 변환 경계를 설계한다.

- time_series_15m Phase 1 완료: 원본 해시·스키마를 재확인하고 255일·24,480 슬롯을 canonical 시계열로 고정했다. 시간 이상 일자 2개에 따른 2개 단절을 가로지르는 96→1 window 192개를 제외해 24,192개를 유지했다.
- `experiment-evaluation-agent` 판정은 통과다. 데이터 계약은 유효하나 feature 가용성, fold, 모델 성능은 아직 결론내리지 않았다.

- `time_series_15m`의 7개 phase 계획을 `phase/time_series_15m_phase1.md`부터 `time_series_15m_phase7.md`에 작성했다. 계획 단계만 완료했으며 Phase 1 데이터 감사와 모델 실행은 아직 시작하지 않았다.
- 각 phase는 `phase-execute-check` 선행 판정, phase 보고, `experiment-evaluation-agent`의 진행도·방법·결과 의미·대안 평가를 요구한다.

- `experiment-evaluation-agent` 스킬을 `.agents/skills/experiment-evaluation-agent/SKILL.md`에 추가했다. 각 phase와 전체 실험 종료 시 진행도, 시간순성·누수·재현성, 결과의 통계적·실무적 의미, 원인 가설과 대안을 평가하고 별도 평가 보고서와 로그를 남기도록 했다.
- 스킬의 경로, YAML 앞부분, 이름, 본문, 한자 문자 금지, 불필요한 보조 파일 유무를 수동 검사했다. `quick_validate.py`는 가상환경에 `yaml` 모듈이 없어 자동 형식 검사를 수행하지 못했다.

- 새 `time_series_15m` 실험 트랙을 위한 디렉터리·파일 계약을 추가했다. 기존 day-ahead 산출물은 `reports/regression/`에 보존하고, 새 결과는 `reports/time_series_15m/`, 설정과 manifest는 `artifacts/configs/time_series_15m/`에 격리한다.
- `src/services/sequence_data.py`는 timestamp가 연속된 15분 구간에서만 입력·target window를 만들며, 끊긴 구간을 가로지르는 window를 차단한다. 아직 LSTM/GRU를 학습하거나 성능을 주장하지 않았다.

- Phase 6 완료: `reports/final_summary.md`에 데이터 범위, S0/S1 feature 계약, 4개 walk-forward fold 결과, 누수 진단, 위험·불확실성 평가, 배포 보류 근거, 재실행 명령을 통합했다. S0 계절 나이브가 슬롯 오차 비교에서 최선이지만 위험 재현율 0.0588과 최대 90% 구간 포함률 0.6742로 운영 배포는 보류한다.
- 미검증 항목: S1 ERP 확정 시점, 기상 발행 시점, 피크 조건부 포함률 및 슬롯별 세부 오차. 원본 데이터는 수정하지 않았다.

- 현재 디렉터리·원본·fold manifest 상태를 재점검했다. 원본 `okm_augumented_2021.csv`는 437,447 bytes, SHA-256 `8f7af2e49366c93e1d6f5fdef4b5e350066c1792ac463c2c2886e370f4674830`, 6,168행이며 시간 이상 48행(20210713·20210715)을 유지한다.
- `artifacts/configs/fold_manifest.json`은 존재하며 seed `20260929`, expanding-window 4개 fold, canonical 255일, 제외 48행, 총 검증 12,960슬롯을 기록한다. `reports/current_status.md`의 오래된 “fold manifest 없음” 문구를 정정했다.
- `skill-creator`로 `.agents/skills/phase-execute-check/SKILL.md`를 추가했다. 이 스킬은 phase 실행 전에 `logs/progress.md`, `reports/current_status.md`, phase 문서와 직접 선행 산출물을 읽어 진행 가능 또는 진행 보류를 읽기 전용으로 판정한다.
- `skill-validator` 기준으로 경로·케밥 이름·YAML·한국어 본문·한자 금지·불필요한 보조 파일·생성 근거 반영을 검사해 통과했다.
- Phase 1 읽기 전용 감사를 실행했다. `data/raw/okm_augumented_2021.csv`의 SHA-256은 가이드북 기록과 동일하며, 6,168행·18열, 유효 24시간 일자 255일, 시간 이상 48행(20210713·20210715), 풍속 3행·강수량 1행 결측을 재확인했다.
- 공장인원 감사는 소수 첫째 자리 반올림 비교가 아니라 `생산량 / (15분+30분+45분+60분)`의 비반올림 비율을 `1e-8` 허용오차로 비교하도록 `src/services/data.py`를 수정했다. 비결측 6,151행이 모두 일치하며, 누수 변수로서 주모형 제외 규칙은 변함없다.
- 프로젝트 `.venv`를 생성하고 Python 3.12.10, `numpy 2.5.3`, `scikit-learn 1.9.1`, `pytest 8.4.2`를 설치했다. `.venv\\Scripts\\python.exe -m py_compile src/main.py src/services/data.py src/services/experiment.py` 및 `.venv\\Scripts\\python.exe src/main.py --audit-only`가 성공했고, 감사 보고서를 생성 코드로 재생성했다.
- 회귀 검증으로 `.venv\\Scripts\\python.exe -m pytest tests`를 실행해 `tests/test_data_audit.py` 1건이 통과했다. 이 테스트는 CSV 표시 정밀도 내 공장인원 비율을 반올림 없이 판정함을 고정한다.
- Phase 2 시간 가용성 검토를 실행해 `reports/feature_availability.md`를 생성했다. S0는 목표일 달력·전기요금(계절)·인건비와 이전 유효 일자의 `P_day` lag·7일 요약만, S1은 여기에 목표일 생산량만 조건부로 더한다.
- 기상 관측값·공장인원·목표일/이후 전력 및 `P_hour`·`P_day`·제공 평균은 S0/S1에서 차단했다. S1 ERP 확정·수정 시각과 S2 기상 예보 발행시각은 계속 `검증 필요`다.
- `.venv\\Scripts\\python.exe -m py_compile src/services/experiment.py tests/test_data_audit.py` 및 `.venv\\Scripts\\python.exe -m pytest tests`를 실행해 테스트 2건이 통과했다. 추가 테스트는 S0에 목표일 생산량·공장인원이 없고 S1만 생산량을 추가함을 검증한다.
- Phase 3을 실행했다. `--plan-only` 경로를 추가해 모델 학습 없이 `reports/experiment_design.md`와 `artifacts/configs/fold_manifest.json`을 생성했다.
- canonical 유효 일자 255개는 최초 학습 120일 뒤 expanding 검증 4개 fold(34·34·34·33일)로 배정했다. 각 검증일은 한 fold에만 속하며, 시간 이상 2일·48행은 manifest에 기록했다.
- `.venv\\Scripts\\python.exe -m py_compile src/main.py src/services/data.py src/services/experiment.py tests/test_data_audit.py`와 `.venv\\Scripts\\python.exe -m pytest tests`를 실행해 테스트 3건이 통과했다. 새 회귀 테스트는 fold의 시간 순서, 검증일 전체 배정, manifest 제외 행 기록을 검증한다.
- Phase 4 전체 walk-forward 모델 실행을 완료했다. seasonal naive, RF, HGB, soft voting, direct daily peak 회귀와 공장인원 누수 진단을 4개 fold의 S0/S1 계약으로 실행했다.
- 실행 산출물 검증 결과 `metrics_by_fold.csv`·`model_comparison.csv` 80행, `daily_predictions.csv` 270행, `leakage_ablation.csv` 4행이며 4개 fold·S0/S1 8개 조합과 모델·과제 구성이 완결됐다. 지표의 MAE·RMSE 수치 형식 오류는 없었다.
- `.venv\\Scripts\\python.exe -m pytest tests`를 재실행해 3건이 통과했다. 성능 우열과 배포 가능성 결론은 Phase 5 분석 전까지 기록하지 않는다.
- Phase 5를 실행해 `reports/phase5_evaluation.md`와 `reports/uncertainty_coverage.csv`를 생성했다. out-of-fold 가중 집계에서 seasonal naive의 슬롯 MAE는 23.4309, 파생 `P_day` MAE는 30.5704로 비교 모델 중 가장 낮았다.
- 위험 분류는 S0/S1 모두 고위험 17일 중 1일 탐지(recall 0.0588, FN 16)였고, 명목 90% 구간 coverage는 0.4049~0.6742였다. 공장인원 포함 S0 RF는 MAE가 23.2632 낮았으나 누수 진단 전용이다.
- 피크 조건부 coverage와 반복 profile·시간대별 슬롯 오류는 저장된 slot별 예측구간 또는 예측값이 없어 이번 산출물만으로 계산하지 못했다. 이를 제한사항으로 남기며 배포 가능성 결론을 보류한다. `.venv\\Scripts\\python.exe -m pytest tests`는 3건 통과했다.
- 실험 지도 계획을 `phase/phase1.md`부터 `phase/phase6.md`까지 작성했다. 단계는 데이터 계약 재검증, S0/S1 가용성 승인, walk-forward 계약, 모델 실행, 피크·누수 평가, 재현성 보고 순서다.
- 이 계획은 아직 모델 실행 결과가 아니라 실행 게이트다. ERP 생산계획 확정 시각과 기상 예보 발행 시각은 계속 `검증 필요`이며, S1·S2 배포 주장은 보류한다.

- Codex 협업을 위한 프로젝트 기본 구조를 초기화했다.
- `ML_EXPERIMENT_AGENT_ARCHITECTURE.md`의 스킬 설계에 따라 `data-audit`, `temporal-leakage-review`, `walk-forward-evaluation`, `experiment-reporting`을 `.agents/skills/`에 추가했다.
- 각 스킬은 각각 데이터 감사, 시간 가용성 및 누수 판정, 시간순 fold 평가, 재현성 보고 역할을 지원한다.
- `skill-validator` 절차로 경로, 케밥 표기 이름, YAML 앞부분, 한국어 본문, 빈 본문·임시 문구, 기본·확장 한자 범위, 생성 근거 문서 요구 반영을 검사했고 네 스킬 모두 통과했다.
- 제한사항: ERP 생산계획 등록 시각과 기상 예보 발행 시각은 제공 자료로 확인되지 않았으므로 스킬에도 `검증 필요` 조건으로 남겼다.
- 현재 실험 구현 상태를 `reports/current_status.md`에 기록했다. 데이터 감사와 day-ahead walk-forward 코드, 로컬 `.venv` 및 의존성 설치는 완료했으나, 컴파일·감사 재실행과 전체 모델 학습은 사용자 중단으로 아직 완료되지 않았다.
- 미생성 산출물: `reports/feature_availability.md`, `reports/experiment_design.md`, fold별 지표·모델 비교·누수 ablation·최종 요약, fold manifest. 성능 또는 배포 가능성에 대한 결론은 기록하지 않았다.
