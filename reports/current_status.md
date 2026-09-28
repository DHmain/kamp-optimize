# 현재 실험 상태

기록 시점: 2026-09-29

## 완료

- 원본 CSV 감사 코드를 `src/services/data.py`에 구현했다.
- 이전 감사 실행으로 `reports/data_validation.md`를 생성했고, 원본 SHA-256, 6,168행·18열, 255개 유효 일자, 시간 이상 48행과 대상 일자 2개를 기록했다.
- 시간 이상 일자는 시간순으로 복원하지 않고 목표일과 lag 원천에서 제외하도록 구현했다.
- S0/S1 day-ahead 실험 코드와 walk-forward fold 생성 코드를 `src/services/experiment.py`에 추가했다.
- 프로젝트 로컬 `.venv` 가상환경을 만들고 `numpy`, `scikit-learn`, `pytest`를 설치했다.

## 진행 중

- S0/S1 feature 가용성 보고서와 실험 설계서는 전체 실험 시작 시 자동 생성되도록 구현되어 있다.
- seasonal naive, RF, HGB, 내부 시간순 확률 보정 RF-HGB soft voting, direct daily peak 회귀, 공장인원 누수 진단 ablation을 같은 expanding fold에서 실행하도록 구현되어 있다.

## 미실행·미검증

- 코드 컴파일 및 `--audit-only` 재실행 명령은 사용자 중단으로 완료 결과를 얻지 못했다.
- 전체 walk-forward 학습은 아직 실행하지 않았다. 따라서 `metrics_by_fold.csv`, `model_comparison.csv`, `leakage_ablation.csv`, `daily_predictions.csv`, fold manifest는 아직 없다.
- 결과가 없으므로 `final_summary.md`와 모델 성능·배포 가능성에 관한 결론은 아직 작성하지 않았다.
- `data_validation.md`는 공장인원 산식의 소수 첫째 자리 반올림 판정 보완 후 재생성이 필요하다.

## 계속 진행 조건

1. `.venv\\Scripts\\python.exe -m py_compile src/main.py src/services/data.py src/services/experiment.py`
2. `.venv\\Scripts\\python.exe src/main.py --audit-only`
3. `.venv\\Scripts\\python.exe src/main.py`
4. `pytest tests`

ERP 생산계획 확정 시각과 기상 예보 발행 시각은 여전히 **검증 필요**다. S1은 이 가정 아래의 확장 시나리오로만 해석하며, 기상 관측값은 S0/S1에서 제외한다.
