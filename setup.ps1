$ErrorActionPreference = 'Stop'
if (-not (Test-Path .env)) {
    @(
        "POSTGRES_PASSWORD=$([guid]::NewGuid().ToString('N'))",
        "DEMO_TOKEN_A=$([guid]::NewGuid().ToString('N'))",
        "DEMO_TOKEN_B=$([guid]::NewGuid().ToString('N'))",
        "GENERATION_SECONDS=30"
    ) | Set-Content -Encoding ascii .env
    Write-Host "Local secrets generated in .env. Do not share or commit this file."
} else {
    Write-Host ".env already exists; keeping existing settings."
}
