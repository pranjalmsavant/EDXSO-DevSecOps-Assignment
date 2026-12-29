$ErrorActionPreference = 'Stop'
if (-not (Test-Path .env)) {
    powershell -ExecutionPolicy Bypass -File .\setup.ps1
}
foreach ($name in @('STUDIO_API_PASSWORD','STUDIO_WORKER_PASSWORD','STUDIO_MONITOR_PASSWORD')) {
    if (-not (Get-Content .env | Where-Object { $_ -like "$name=*" })) {
        Add-Content -Encoding ascii .env "$name=$([guid]::NewGuid().ToString('N'))"
    }
}
# Stop old runtime services before migrating; leave volumes intact.
docker compose stop api worker probe
if ($LASTEXITCODE -ne 0) { throw 'Could not stop existing services.' }
docker compose up -d db
if ($LASTEXITCODE -ne 0) { throw 'Database start failed.' }
$ready = $false
for ($i=0; $i -lt 30; $i++) {
    docker compose exec -T db pg_isready -U studio -d studio | Out-Null
    if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    Start-Sleep -Seconds 2
}
if (-not $ready) { throw 'Database did not become ready.' }
docker compose exec -T db psql -v ON_ERROR_STOP=1 -U studio -d studio -f /docker-entrypoint-initdb.d/02-security.sql
if ($LASTEXITCODE -ne 0) { throw 'Database security migration failed.' }
# Remove the now-disabled docs link without changing frontend features.
if (Test-Path app/web.html) {
    (Get-Content app/web.html -Raw).Replace('<a href="/docs">API documentation</a>','') | Set-Content -Encoding utf8 app/web.html
}
docker compose up -d --build
if ($LASTEXITCODE -ne 0) { throw 'Deployment failed.' }
