# Phase 4 — 기준선 및 모델 포트폴리오 실행

## 목적

동일한 fold 계약에서 슬롯 회귀, 일일 피크 회귀, 피크 위험 확률을 실행한다. 모델 수를 늘리는 것보다 기준선과 공정한 비교를 우선한다.

## 실행 순서

1. 전주 동일 15분 슬롯 또는 seasonal naive를 먼저 실행해 예측 파일 형식·지표 계산·fold 경계를 검증한다.
2. S0에서 Random Forest와 HistGradientBoosting의 96-slot 회귀를 실행한다.
3. 동일한 승인 feature와 fold로 S1을 별도 실행한다. S1 결과 파일과 표에는 ERP 확정시각 `검증 필요`를 포함한다.
4. 학습 fold에서만 `P_day`와 `T=Q95(P_day)`를 만들고, RF-HGB 확률을 시간순 내부 보정 후 soft voting으로 결합한다.
5. direct daily peak regressor는 보조 ablation으로 실행한다. 슬롯 예측을 대체하는 주모형으로 미리 선언하지 않는다.

## 탐색·기록 원칙

- seed는 `20260929`로 고정하고, 모델 파라미터·라이브러리 버전·입력 feature 순서·실행 명령을 기록한다.
- 하이퍼파라미터 선택도 학습 구간 내부의 시간순 검증만 사용한다. validation fold를 탐색에 재사용하지 않는다.
- 모델 실패, 단일 클래스 위험일, 결측, 추정 불가 PR-AUC는 숨기지 않고 상태와 원인을 기록한다.

## 필수 산출물

- `artifacts/configs/fold_manifest.*`, 모델별 실행 메타데이터, fold·시나리오·모델 식별자가 있는 예측 파일
- `reports/metrics_by_fold.csv`, `reports/model_comparison.csv`, `reports/daily_predictions.csv`

## 통과 기준

- 기준선·RF·HGB·soft voting·direct peak ablation이 동일 평가 규약에서 비교 가능하다.
- S0/S1을 합쳐 평균낸 단일 성능표만으로 결론을 내리지 않는다.

