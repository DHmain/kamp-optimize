# Time Series 15m Phase 3

`$walk-forward-evaluation`로 96-step 입력, 1-step 예측을 기본 계약으로 고정하고 672-step·4-step은 ablation으로만 둔다. 시간순 expanding 또는 rolling fold, train-only 적합, 동일 평가 표본을 manifest에 기록한다. 산출물은 설계서·설정·fold manifest와 `logs/phase_time_series_15m_3.md`다. 종료 평가는 fold 경계와 재현성을 확인한다.
