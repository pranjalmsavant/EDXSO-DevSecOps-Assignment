# Deployment and rollback runbook
## Prerequisites and environment
Docker Desktop with Linux containers and Docker Compose, Git, PowerShell; local-only ports 8000, 3000, 9090. Initial roles generated from .env.example using setup.ps1 and security-setup.ps1. Do not share .env or output of docker compose config containing secrets. No AWS or paid accounts required.

## Start / upgrade
Run setup.ps1, then security-setup.ps1, from repository root. This starts the database and runs db/security.sql without deleting data. Review migration stdout; run docker compose ps and docker compose logs --tail=50 api worker dispatcher edge collector. Verify all services, run smoke test, validate Prometheus target and Grafana. On fresh installations, create a synthetic demo-b job before running the existing cross-user security test: use its demo token and a unique idempotency key through the API, then wait for success. Never publish tokens.

## Stop / restore
docker compose down stops services while retaining named volumes; docker compose up -d --build restarts. Never use down -v unless explicitly destroying a disposable demo. Back up database volumes and test restore before a real migration. For rollback, choose a verified prior Git commit/image, review schema compatibility, restore configuration, and rebuild only affected services. Do not automatically undo least-privilege permissions or delete queues; incompatible schema rollback requires a rehearsed migration/restore plan.

## Controlled frontend incident
In PowerShell set FRONTEND_API_BASE to http://localhost:8000/api using the Env: drive, recreate api with docker compose up -d --force-recreate api, observe FrontendApiContractBroken at localhost:9090/alerts. Remove the environment variable and recreate API; verify alert becomes inactive. Nginx resolves API service names dynamically. No real customer traffic or credits are involved.

## Reconciliation
POST generation reserves credits in the same transaction as job creation. Jobs protect uniqueness by user and idempotency key; worker claims queued jobs using row locking, a run token and a lease. Success writes the unique ledger and decrements balance/reservation atomically. Failed attempts retry up to three; terminal failure releases the reservation. The dispatcher reschedules expired running jobs and recovers unpublished jobs; long queue outages can delay reservation release. Do not delete jobs or ledger entries to correct credits. Production needs a supervised reconciliation report for stale reservations and auditable adjustments.

## Readiness and escalation
Run release security gates; unresolved high/critical findings block release. Check dashboard, probe, worker and ledger. Confirm synthetic users cannot read each other's jobs. If an incident occurs, use the incident response runbook. No real production deployment or external notification delivery is configured.
