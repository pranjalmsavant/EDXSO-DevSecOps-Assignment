$ErrorActionPreference = 'Stop'
if (-not (Test-Path .git)) { throw 'Run this from the existing Git repository.' }
if (git ls-files -- .env) { throw '.env is tracked. Stop; remove it from Git and rotate secrets before publication.' }
foreach ($file in @('.gitignore','.dockerignore')) {
    foreach ($rule in @('.scan-tmp/','*.tar','*.zip')) {
        if (-not (Select-String -Path $file -SimpleMatch -Pattern $rule -Quiet)) {
            Add-Content -Encoding ascii $file $rule
        }
    }
}
$root=(Get-Location).Path
$scan=Join-Path $root '.scan-tmp'
$reports=Join-Path $root 'reports/security'
New-Item -ItemType Directory -Force $reports | Out-Null
New-Item -ItemType Directory -Force "$scan/source" | Out-Null
# Export only Git-visible source files, excluding generated reports and any .env files.
$files=git ls-files --cached --others --exclude-standard | Sort-Object -Unique
foreach ($file in $files) {
    if ($file -match '(^|/)\.env($|\.)' -and $file -ne '.env.example') { continue }
    if ($file -match '^(reports/|\.scan-tmp/)') { continue }
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {continue}
    $destination=Join-Path "$scan/source" $file
    New-Item -ItemType Directory -Force (Split-Path $destination) | Out-Null
    Copy-Item -LiteralPath $file -Destination $destination -Force
}
Write-Host '1/3: Secret scan (Git-visible source only, redacted output)'
docker run --rm -v "${scan}/source:/source:ro" -v "${reports}:/reports" ghcr.io/gitleaks/gitleaks:v8.24.2 dir /source --redact --report-format json --report-path /reports/gitleaks.json
$secret=$LASTEXITCODE
Write-Host '2/3: Python dependency vulnerability audit'
docker run --rm -v "${root}:/repo:ro" -v "${reports}:/reports" python:3.12-slim sh -c 'pip install --quiet pip-audit==2.9.0 && pip-audit -r /repo/requirements.txt --format json --output /reports/pip-audit.json'
$deps=$LASTEXITCODE
Write-Host '3/3: Application container image vulnerability scan'
docker image save -o "$scan/studio-image.tar" edxso-devops-assignment-api
if ($LASTEXITCODE -ne 0) { throw 'Application image export failed.' }
docker run --rm -v "${scan}:/scan:ro" -v "${reports}:/reports" aquasec/trivy:0.63.0 image --input /scan/studio-image.tar --scanners vuln --severity HIGH,CRITICAL --format json --output /reports/trivy.json --exit-code 1
$image=$LASTEXITCODE
@(
    "Gitleaks exit code: $secret",
    "pip-audit exit code: $deps",
    "Trivy exit code: $image",
    "0 = scan completed without gate violations; nonzero = findings or tool failure; inspect JSON and console.",
    "Scan timestamp UTC: $([DateTime]::UtcNow.ToString('o'))"
) | Tee-Object -FilePath "$reports/scan-status.txt"
Remove-Item "$scan/studio-image.tar" -Force
Write-Host "Reports saved in reports/security. Review nonzero codes before release."
if ($secret -ne 0 -or $deps -ne 0 -or $image -ne 0) { exit 1 }
