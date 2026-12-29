# EDXSO DevSecOps & Product Security assignment
A fictional AI video studio simulation. No real AI generation, payments, customer data or cloud account are used.

## Demonstrated outcomes
- Durable asynchronous job creation; Redis and Celery process simulated 30-second generation.
- Atomic credit reservation and successful settlement; failed jobs retry three times and release reservation. Duplicate requests reuse the job.
- Docker Compose reproducibility, a Grafana dashboard, Prometheus alerts and a separate frontend contract probe.
- Fifty concurrent virtual users: 50/50 accepted and completed in each measured run; worker optimization reduced total completion from 753.31s to 212.73s, with an API latency regression.
- Nginx route restrictions and rate limits; least-privilege PostgreSQL runtime roles and row-level security; 27 out of 40 rapid local requests blocked.
- Gitleaks and pip-audit final exit 0. Trivy final exit 1: **release blocked pending review of remaining high/critical image findings**. GitHub workflow is configured; check its actual run before claiming CI success.

## Quick start (Windows PowerShell)
Prerequisites: Windows 11 with Docker Desktop Linux engine and Docker Compose; Git; free disk space and internet for pulling public images.

```powershell
powershell -ExecutionPolicy Bypass -File .\setup.ps1
powershell -ExecutionPolicy Bypass -File .\security-setup.ps1
docker compose ps
powershell -ExecutionPolicy Bypass -File .\smoke-test.ps1
```

The first script generates synthetic local credentials; the second generates database role secrets, applies the idempotent migration and starts the stack. Keep .env private. Never add real credentials to this demo.
- App: http://localhost:8000
- Grafana: http://localhost:3000/d/studio-overview/studio-overview
- Prometheus alerts: http://localhost:9090/alerts
- Prometheus targets: http://localhost:9090/targets
- API documentation and operational metrics are intentionally blocked at the application edge.

See [deployment runbook](docs/DEPLOYMENT-RUNBOOK.md), [incident response](docs/INCIDENT-RESPONSE-RUNBOOK.md), [release gates](docs/RELEASE-GATES.md), [incident postmortem](docs/INCIDENT-POSTMORTEM.pdf), [load test report](reports/LOAD-TEST-REPORT.md), [security assessment](reports/SECURITY-ASSESSMENT.md), [findings register](reports/FINDINGS-REGISTER.csv), [AI disclosure](docs/AI-DISCLOSURE.md), and [submission evidence checklist](docs/evidence/README.md).

## Architecture
![System architecture](docs/diagrams/system-architecture.png)
![Security trust boundaries](docs/diagrams/security-boundaries.png)
![Security assessment](docs/diagrams/risk-assessment.png)

## Known limitations
No public production deployment, TLS, full identity provider, object storage, real video vendor, managed WAF or CAPTCHA. Local bearer tokens are test-only, Redis is not authenticated inside the Docker network, and the Docker host is trusted. The private service network is shared and not fully segmented. Dispatch is at-least-once with a five-minute queued redelivery interval and 120-second running lease; long outages can retain reserved credits until service recovery. Real payment/vendor side effects require independent idempotency and reconciliation. Prometheus evaluates alert rules but does not send email or Slack notifications. The independent probe checks the frontend API contract and health rather than completing a real browser generation. Production releases remain blocked by unresolved image scan findings and require further security review.
