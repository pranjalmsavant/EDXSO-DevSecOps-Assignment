$ErrorActionPreference = 'Stop'
$token = ((Get-Content .env | Where-Object { $_ -like 'DEMO_TOKEN_A=*' }) -split '=',2)[1]
$headers = @{ Authorization = "Bearer $token" }
$base = 'http://localhost:8000'
Write-Host 'Health:'
Invoke-RestMethod "$base/health"
Write-Host 'Credits before:'
Invoke-RestMethod "$base/api/credits" -Headers $headers
$headers['Idempotency-Key'] = [guid]::NewGuid().ToString()
$body = @{ title = 'Fictional demo video' } | ConvertTo-Json
$job = Invoke-RestMethod "$base/api/generate" -Method Post -Headers $headers -ContentType 'application/json' -Body $body
Write-Host "Job created: $($job.job_id)"
$repeat = Invoke-RestMethod "$base/api/generate" -Method Post -Headers $headers -ContentType 'application/json' -Body $body
if ($repeat.job_id -ne $job.job_id) { throw 'Duplicate request created a new job!' }
Write-Host 'Duplicate request reused the same job.'
for ($i=0; $i -lt 45; $i++) {
    $status = Invoke-RestMethod "$base/api/jobs/$($job.job_id)" -Headers $headers
    Write-Host "Job status: $($status.status)"
    if ($status.status -eq 'succeeded' -or $status.status -eq 'failed') { break }
    Start-Sleep -Seconds 3
}
if ($status.status -ne 'succeeded') { throw 'Job did not succeed before test deadline.' }
Write-Host 'Credits after:'
Invoke-RestMethod "$base/api/credits" -Headers $headers
