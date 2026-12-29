# Stage 2: monitoring
Run docker compose up -d --build from the existing project. The override is loaded automatically. Do not remove database volumes.
Open http://localhost:3000/d/studio-overview/studio-overview for the provisioned Grafana dashboard, http://localhost:9090/alerts for alert states, and http://localhost:8000 for the demo frontend.

Generate normal traffic using the existing smoke test. To demonstrate the fictional incident safely, in PowerShell:
```powershell
$env:FRONTEND_API_BASE="http://localhost:8000/api"
docker compose up -d --force-recreate api
```
Wait approximately 60–90 seconds and capture the Prometheus alert FrontendApiContractBroken firing. Restore:
```powershell
Remove-Item Env:FRONTEND_API_BASE
docker compose up -d --force-recreate api
```
Confirm the alert returns to inactive after the next evaluations. This is a deliberately misconfigured local demo; no real users or credits are affected. The independent probe checks the served configuration and same-origin health path, not full browser functionality or a credit-consuming generation. The UI blocks unexpected endpoint configuration rather than sending credentials to another host.

Metrics: HTTP counters and latency histograms, queue length (database waiting jobs versus Redis ready messages), persisted job counts and lifetime failure ratio, worker ping, database and Redis health. Zero or missing values should be interpreted with scrape health. Use a longer window for real operational rates. Prometheus evaluates seven alert rules with action annotations; email/Slack delivery is not configured. Grafana is local-only anonymous read-only for demo viewing. Retain real screenshots and timestamps; do not claim a result until observed. Stage 2 code is AI-assisted, syntax/configuration checked where possible, and still needs candidate runtime verification.
