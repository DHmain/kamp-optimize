# 자원 최적화 AI 데이터셋

공장 전력 수요의 15분 단위 예측과 일일 피크 위험 분석을 위한 실험 프로젝트입니다.

## 시작하기

```powershell
.\scripts\setup.ps1
.\scripts\run.ps1
.\scripts\test.ps1
```

원본 데이터와 공식 정의는 각각 `자원 최적화 AI 데이터셋.csv` 및
`official_guidebook_reconciliation.md`를 기준으로 합니다. 상세 요구사항은
`docs/requirements.md`를 확인하세요.

## 디렉터리 안내

- `src/`: API, 서비스, 모델, 공통 유틸리티
- `tests/`: 자동화된 검증 코드
- `docs/`: 요구사항·아키텍처·개발 규칙
- `tasks/`: 백로그와 현재 작업
- `logs/`: 진행 현황과 버그 기록
- `.agents/`: Codex 작업 맥락과 재사용 작업 지침
