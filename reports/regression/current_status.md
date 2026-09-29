# 현재 실험 상태

> 이 문서는 완료된 day-ahead 회귀 실험의 상태 기록이다. 새 15분 롤링 시계열 AI 실험은 별도 트랙이며 `docs/time_series_15m_experiment.md`와 `reports/time_series_15m/`을 참조한다. 두 실험의 성능은 직접 비교하지 않는다.

기록 시점: 2026-09-29 12:01 KST

## 최종 상태

- Phase 1~6의 데이터 감사, feature 가용성 분리, walk-forward 설계, 모델 실행, 사후 평가, 최종 보고가 완료되었다.
- 최종 보고서: `reports/final_summary.md`
- 운영 배포: 보류. S0 계절 나이브가 슬롯 예측 비교 기준에서 최선이지만, 피크 위험 재현율 0.0588과 최대 90% 구간 포함률 0.6742는 운영 판단에 부족하다.
- 후속 검증: ERP 생산계획 확정 시점, 기상 자료 발행 시점, 일자별 슬롯 예측 저장에 기반한 피크 조건부 포함률과 시간대별 오차.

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

- 없음.

## 미실행·미검증

- 피크 조건부 coverage, 반복 profile, 시간대별 슬롯 오류는 현재 저장 산출물만으로 계산할 수 없다.
- 최종 요약은 작성됐으나, 피크 조건부 coverage·반복 profile·시간대별 슬롯 오류는 현재 저장 산출물만으로 계산할 수 없다.

## 계속 진행 조건

1. ERP 생산계획 확정 시점과 기상 자료 발행 시점을 확인한다.
2. 일자별 슬롯 예측·구간·임계값을 저장해 피크 조건부 보정과 위험 재현율 기준을 재검증한다.

ERP 생산계획 확정 시각과 기상 예보 발행 시각은 여전히 **검증 필요**다. S1은 이 가정 아래의 확장 시나리오로만 해석하며, 기상 관측값은 S0/S1에서 제외한다.
