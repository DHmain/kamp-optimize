$ErrorActionPreference = 'Stop'

if (Get-Command pytest -ErrorAction SilentlyContinue) {
    pytest tests
    exit $LASTEXITCODE
}

Write-Host 'pytest가 설치되지 않았거나 테스트가 아직 없습니다.'
