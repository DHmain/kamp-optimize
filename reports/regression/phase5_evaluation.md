# Phase 5 평가

## 집계 방법

- 모든 값은 expanding walk-forward의 out-of-fold 결과만 사용했다. 슬롯 회귀는 검증 슬롯 수, 일일 피크·위험·우선순위는 검증 일 수로 가중 집계했다.
- `P_day`는 원본 라벨이 아닌 일 내 최대 15분 부하의 파생 지표다. S1은 목표일 생산계획이 00:00 전에 확정된다는 검증 필요 가정의 조건부 결과다.

## 회귀

| scenario | model | task | mae | rmse | denominator |
| --- | --- | --- | --- | --- | --- |
| S0 | hgb | slot_regression | 33.3203 | 46.7326 | 12960 |
| S0 | rf | slot_regression | 41.6399 | 62.6555 | 12960 |
| S0 | seasonal_naive | slot_regression | 23.4309 | 39.9233 | 12960 |
| S0 | soft_voting | slot_regression | 36.9619 | 53.7183 | 12960 |
| S1 | hgb | slot_regression | 31.7167 | 45.1996 | 12960 |
| S1 | rf | slot_regression | 41.6986 | 62.9444 | 12960 |
| S1 | seasonal_naive | slot_regression | 23.4309 | 39.9233 | 12960 |
| S1 | soft_voting | slot_regression | 36.1944 | 53.1130 | 12960 |
| S0 | hgb | p_day_from_slots | 53.6646 | 64.2003 | 135 |
| S0 | rf | p_day_from_slots | 54.7502 | 71.8194 | 135 |
| S0 | seasonal_naive | p_day_from_slots | 30.5704 | 50.7261 | 135 |
| S0 | soft_voting | p_day_from_slots | 55.2829 | 68.5964 | 135 |
| S1 | hgb | p_day_from_slots | 52.1642 | 62.6325 | 135 |
| S1 | rf | p_day_from_slots | 54.7259 | 72.0973 | 135 |
| S1 | seasonal_naive | p_day_from_slots | 30.5704 | 50.7261 | 135 |
| S1 | soft_voting | p_day_from_slots | 54.7286 | 68.1289 | 135 |
| S0 | direct_peak_rf | p_day_regression | 47.1893 | 60.5169 | 135 |
| S1 | direct_peak_rf | p_day_regression | 48.5950 | 62.2797 | 135 |

## 위험 분류

| scenario | days | positives | f1 | precision | recall | pr_auc | brier | tn | fp | fn | tp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| S0 | 135 | 17 | 0.1111 | 1.0000 | 0.0588 | 0.2561 | 0.1062 | 118 | 0 | 16 | 1 |
| S1 | 135 | 17 | 0.1111 | 1.0000 | 0.0588 | 0.2602 | 0.1076 | 118 | 0 | 16 | 1 |

## 우선순위와 불확실성

| scenario | model | set_hit_at_3 | nominal_coverage | overall_slot_coverage | day_denominator |
| --- | --- | --- | --- | --- | --- |
| S0 | hgb | 0.3457 | 0.9000 | 0.4049 | 135 |
| S0 | rf | 0.2840 | 0.9000 | 0.4847 | 135 |
| S0 | seasonal_naive | 0.3827 | 0.9000 | 0.6742 | 135 |
| S0 | soft_voting | 0.3654 | 0.9000 | 0.4616 | 135 |
| S1 | hgb | 0.3531 | 0.9000 | 0.4336 | 135 |
| S1 | rf | 0.2691 | 0.9000 | 0.4878 | 135 |
| S1 | seasonal_naive | 0.3827 | 0.9000 | 0.6742 | 135 |
| S1 | soft_voting | 0.3358 | 0.9000 | 0.4694 | 135 |

전체 슬롯 coverage는 저장된 90% 잔차 구간 기준이다. 피크 조건부 coverage는 슬롯별 예측구간의 일자별 보존 결과가 없어 이 실행 산출물만으로 계산할 수 없다. 이는 다음 실행에서 보완할 측정 공백이다.

## 공장인원 누수 진단

| metric | without_personnel | with_personnel | difference |
| --- | --- | --- | --- |
| mae | 41.6399 | 18.3768 | -23.2632 |
| rmse | 62.6555 | 28.4472 | -34.2083 |

공장인원 포함 결과는 누수 진단 전용이며 어떤 경우에도 배포 후보가 아니다.

## 오류 조건 관찰

| scenario | stratum | days | direct_peak_mae |
| --- | --- | --- | --- |
| S0 | production_zero | 78 | 54.5853 |
| S0 | high_risk_actual | 17 | 45.7361 |
| S1 | production_zero | 78 | 55.8565 |
| S1 | high_risk_actual | 17 | 47.1521 |

생산량 0일과 실제 고위험일의 직접 피크 오차만 사후 층화했다. 반복 profile과 시간대별 슬롯 오차는 슬롯별 예측을 별도 저장하지 않아 이 산출물만으로 검증할 수 없으며, 인과 해석을 하지 않는다.
