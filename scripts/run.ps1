$ErrorActionPreference = 'Stop'

if (Test-Path 'src/main.py') {
    python src/main.py
    exit $LASTEXITCODE
}

Write-Host '실행 진입점이 아직 없습니다. src/main.py를 추가한 뒤 다시 실행하세요.'
