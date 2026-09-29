# Time Series 15m Phase 3 보고

- 완료 시각: 2026-09-29 17:35 KST
- 목적: S0-rolling 96→1 계약의 시간순 expanding fold와 train-only 적합 경계를 고정했다.
- 변경: `src/services/time_series_experiment.py`, `tests/test_time_series_experiment.py`.
- 설정: 시드 20260929, 초기 학습 11,424 window, 검증 3,192 window씩 4 fold.
- 결과: 전체 24,192개 연속 window가 11,424개 최초 학습과 12,768개 out-of-fold 검증으로 배정됐다. 모든 검증 target은 각 fold 학습 target 뒤에 있다.
- 산출물: `reports/time_series_15m/experiment_design.md`, `artifacts/configs/time_series_15m/fold_manifest.json`, `experiment_config.json`.
- 검증: 시간순 fold·연속성 테스트 5건 통과.
- 한계: 672→4는 실행하지 않은 ablation이며, 모델 학습·성능 결과는 아직 없다.
- 다음 조건: Phase 4는 동일 manifest와 S0-rolling feature만 사용해야 한다.
