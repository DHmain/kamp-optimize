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
- 프로젝트 로컬 `.venv` 가상환경을 만들고 `numpy`, `scikit-learn`, `pytest`를 설치했다.

## 진행 중

- S0/S1 feature 가용성 보고서와 walk-forward 실험 설계서, fold manifest의 생성·검토를 완료했다.
- seasonal naive, RF, HGB, 내부 시간순 확률 보정 RF-HGB soft voting, direct daily peak 회귀, 공장인원 누수 진단 ablation을 같은 expanding fold에서 실행하도록 구현되어 있다.

## 미실행·미검증

- 전체 walk-forward 학습은 아직 실행하지 않았다. 따라서 `metrics_by_fold.csv`, `model_comparison.csv`, `leakage_ablation.csv`, `daily_predictions.csv`, fold manifest는 아직 없다.
- 결과가 없으므로 `final_summary.md`와 모델 성능·배포 가능성에 관한 결론은 아직 작성하지 않았다.

## 계속 진행 조건

1. Phase 4에서 고정된 fold로 기준선·RF·HGB·soft voting·direct peak ablation을 실행한다.
2. `.venv\\Scripts\\python.exe -m pytest tests`를 실행한다.

ERP 생산계획 확정 시각과 기상 예보 발행 시각은 여전히 **검증 필요**다. S1은 이 가정 아래의 확장 시나리오로만 해석하며, 기상 관측값은 S0/S1에서 제외한다.
