$ErrorActionPreference = 'Stop'

$requiredDirectories = @('reports', 'data/raw', 'data/processed')
foreach ($directory in $requiredDirectories) {
    New-Item -ItemType Directory -Force -Path $directory | Out-Null
}

Write-Host '프로젝트 디렉터리를 준비했습니다.'
