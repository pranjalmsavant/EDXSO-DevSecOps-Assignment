$ErrorActionPreference='Stop'
$base='http://localhost:8000'
function Status($url,$headers=@{}) {
    try { [int](Invoke-WebRequest -UseBasicParsing -Uri $url -Headers $headers).StatusCode }
    catch { if ($_.Exception.Response) { [int]$_.Exception.Response.StatusCode } else { throw } }
}
function Expect($name,$actual,$expected) {
    Write-Host "$name : HTTP $actual (expected $expected)"
    if ($actual -ne $expected) { throw "$name failed" }
}
$a=((Get-Content .env | Where-Object {$_ -like 'DEMO_TOKEN_A=*'}) -split '=',2)[1]
$b=((Get-Content .env | Where-Object {$_ -like 'DEMO_TOKEN_B=*'}) -split '=',2)[1]
$job=(docker compose exec -T db psql -U studio -d studio -tA -c "SELECT id FROM jobs WHERE user_id='demo-b' LIMIT 1;").Trim()
if (-not $job) {throw 'Need a completed synthetic demo-b job for ownership test.'}
Expect 'Public metrics blocked' (Status "$base/metrics") 404
Expect 'Public docs blocked' (Status "$base/docs") 404
Expect 'Anonymous credits blocked' (Status "$base/api/credits") 401
Expect 'User A cannot see B job' (Status "$base/api/jobs/$job" @{Authorization="Bearer $a"}) 404
Expect 'User B can see own job' (Status "$base/api/jobs/$job" @{Authorization="Bearer $b"}) 200
docker compose exec -T api python -m app.security_check
if ($LASTEXITCODE -ne 0) {throw 'Database security check failed.'}
Start-Sleep -Seconds 3
$results=@()
for ($i=0;$i -lt 40;$i++) {
    $results += (Status "$base/")
}
$results | Group-Object | Select-Object Name,Count | Format-Table
if ($results -notcontains 429) {throw 'Rate limit was not observed: retry from a faster/local client.'}
Write-Host 'PASS: controlled test of 40 local requests encountered rate limiting.'
Write-Host 'All security checks passed.'
