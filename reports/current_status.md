# 현재 실험 상태

기록 시점: 2026-09-29

## 완료

- 원본 CSV 감사 코드를 `src/services/data.py`에 구현했다.
- `.venv`에서 감사 코드를 재실행해 `reports/data_validation.md`를 생성했고, 원본 SHA-256, 6,168행·18열, 255개 유효 일자, 시간 이상 48행과 대상 일자 2개를 기록했다.
- 공장인원은 소수 첫째 자리 반올림값이 아니라 동시간 `생산량 / (15분+30분+45분+60분)` 비율과 일치함을 확인했다. CSV 표시 정밀도를 고려한 허용오차 `1e-8`에서 비결측 6,151행이 모두 일치하며, 주모형에서는 계속 제외한다.
- 시간 이상 일자는 시간순으로 복원하지 않고 목표일과 lag 원천에서 제외하도록 구현했다.
- S0/S1 day-ahead 실험 코드와 walk-forward fold 생성 코드를 `src/services/experiment.py`에 추가했다.
- `reports/feature_availability.md`를 생성해 S0(달력·요금·인건비·과거 `P_day` 요약)와 S1(S0+목표일 생산량)을 분리 승인했다. 기상 관측값·공장인원·동시점 전력 파생값은 차단했다.
- 모델 학습 없이 `reports/experiment_design.md`와 `artifacts/configs/fold_manifest.json`을 생성해 255개 canonical 유효 일자를 120일 최초 학습과 4개 expanding 검증 fold로 고정했다. 시간 이상 2일·48행을 manifest에 기록했다.
- 고정 fold에서 seasonal naive, RF, HGB, soft voting, direct daily peak 회귀와 공장인원 누수 진단을 실행했다. `metrics_by_fold.csv`·`model_comparison.csv` 80행, `daily_predictions.csv` 270행, `leakage_ablation.csv` 4행을 생성했고 S0/S1·fold 구조를 검증했다.
- Phase 5 평가를 완료해 `phase5_evaluation.md`와 `uncertainty_coverage.csv`를 생성했다. seasonal naive가 이 fold 집계에서 가장 낮은 슬롯·파생 피크 오차를 보였고, 위험 분류 recall은 S0/S1 모두 0.0588(고위험 17일 중 1일 탐지), 명목 90% 구간 coverage는 0.4049~0.6742였다.
- 프로젝트 로컬 `.venv` 가상환경을 만들고 `numpy`, `scikit-learn`, `pytest`를 설치했다.

## 진행 중

- S0/S1 feature 가용성 보고서와 walk-forward 실험 설계서, fold manifest의 생성·검토를 완료했다.
- Phase 6에서 검증된 산출물을 재현성·제한사항·배포 범위와 함께 최종 요약할 준비가 됐다.

## 미실행·미검증

- 피크 조건부 coverage, 반복 profile, 시간대별 슬롯 오류는 현재 저장 산출물만으로 계산할 수 없다.
- `final_summary.md`와 배포 가능성에 관한 최종 결론은 아직 작성하지 않았다.

## 계속 진행 조건

1. Phase 6에서 재현성, S0/S1 분리, 누수 진단, coverage 제한, ERP·기상 시각 미확인 사항을 포함한 최종 요약을 작성한다.
2. `.venv\\Scripts\\python.exe -m pytest tests`를 실행한다.

ERP 생산계획 확정 시각과 기상 예보 발행 시각은 여전히 **검증 필요**다. S1은 이 가정 아래의 확장 시나리오로만 해석하며, 기상 관측값은 S0/S1에서 제외한다.
