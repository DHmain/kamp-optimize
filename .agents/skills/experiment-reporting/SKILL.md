---
name: experiment-reporting
description: 검증된 전력 예측 실험 산출물에서 재현 가능한 최종 요약, 비교표, 제한사항, 실행 기록을 작성할 때 사용한다.
---

# 실험 보고와 재현성

보고는 검증 완료된 산출물만 근거로 작성한다. 입력 자료의 불확실성이나 S1 가정을 실제 배포 성능으로 표현하지 않는다.

1. `reports/data_validation.md`, `reports/feature_availability.md`, `reports/experiment_design.md`, fold별 결과와 설정 파일을 읽어 산출물의 완결성을 확인한다.
2. S0와 S1의 feature, 가정, fold, 지표를 분리한 표로 제시한다. S1에는 목표일 생산계획의 사전 확정 시각이 검증되지 않았다는 제한을 명시한다.
3. 슬롯 예측, 일일 피크 회귀, 피크 이상 분류, set-hit@K, coverage를 각각 대응하는 지표로 보고한다. 단일 지표만으로 모델 우수성을 주장하지 않는다.
4. 기준선, Random Forest, HistGradientBoosting, soft voting, 직접 피크 ablation을 동일 fold 기준으로 비교한다. `공장인원` 결과는 누수 진단 전용임을 표시한다.
5. 원본 파일 해시, 입력 경로, seed, 코드와 설정 버전, fold 경계, 제외 행 수, 실행 명령, 결과 파일 경로를 기록한다.
6. `reports/final_summary.md`와 필요한 비교 CSV를 작성하고, `logs/progress.md`에 실행 여부, 결과, 제한사항, 미검증 가정을 남긴다.
7. 각 phase가 실행 될 때, 또는 실험이 진행 될 때 마다 'current_status_mmddhhmm'를 /log폴더 밑에 남긴다. 

원인 설비나 실제 요금 산정 단위는 제공 자료만으로 특정하지 않는다. 기상 예보 발행 시각 또는 ERP 등록 시각이 확인되지 않으면 해당 가정을 `검증 필요`로 표시한다.
