# Application security assessment — fictional local demo
## Scope and methodology
Only the candidate-owned localhost stack and synthetic demo-a/demo-b users were tested. No external systems, credentials, real customer data, destructive or third-party testing. Inspected browser-facing routes, database runtime permissions, authorization between test accounts, local controlled 40-request page test, dependency and image scans. Production WAF/bot challenge, object storage and external AI vendor are not implemented; no tests are claimed for absent assets.

## Attack surface
| Asset / entry point | Risk | Control |
|---|---|---|
| localhost:8000 /, /api/health | automated discovery / scraping | Nginx method, body size, per-IP limit, route allowlist |
| POST /api/generate | credit abuse, duplicate submissions | bearer authentication, validation, transactional reservation, idempotency |
| GET /api/credits, /api/jobs/{id} | unauthorized cross-user records | ownership checks and RLS |
| /docs, /openapi.json, /metrics | implementation or operational exposure | hidden docs; edge denies unauthorized routes; Prometheus internal network |
| PostgreSQL | excessive permissions / cross-user access | separate API, worker and aggregate monitoring roles, RLS |
| Redis, worker, dispatcher | task abuse, job metadata disclosure | no published host ports, job locking and lease; Redis auth is not implemented |
| Grafana:3000 / Prometheus:9090 | telemetry access | loopback-only test interfaces, viewer dashboard; production auth required |
| repository and container images | leaked secrets, dependency risk | ignored .env, env placeholders, non-root app image, Gitleaks/pip-audit/Trivy |
| Browser | sensitive configuration/logic | relative API base is public, user-entered token is test-only; server-side business rules and secrets not bundled |

Browser inspection required before public submission: open DevTools Network and Sources on localhost; observe same-origin requests, no server-generated password or vendor secret in HTML, and avoid screenshotting bearer tokens. The frontend source implements only UI and public configuration, no proprietary prompts. Actual network/HTML inspection screenshot is still to be captured; do not claim external penetration testing. No object storage, admin HTTP route or Supabase is present; explicit RLS is tested on PostgreSQL instead.

## Observed remediation evidence
- Metrics: HTTP 200 before, 404 after edge.
- Docs: HTTP 200 before, 404 after disabling docs and edge allowlist.
- Database: initial studio runtime role superuser, createdb, createrole true; after the API runs as studio_api and all three false.
- No auth: 401; user A requesting B's job: 404; user B requesting same job: 200. Direct database RLS test hid B's rows under A's context, no context returned zero users, ledger SELECT denied.
- Controlled rapid 40-page-request run: 13 HTTP 200, 27 HTTP 429 (67.5% rate-limited). No comparison to distributed bots or proof of bot identification. Nginx logs rate-limit outcomes.
- Stage 3 smoke test succeeded and duplicate request reused job. Candidate should rerun security and smoke tests after final dependency update.
- Initial Gitleaks 0; pip-audit 1; Trivy 1. Starlette 0.46.2 had high-severity findings and reported fixes. FastAPI upgraded from 0.115.12 to 0.170.1, Starlette pinned to 1.11.2 after a compatible resolver dry-run. Final Gitleaks 0, pip-audit 0, Trivy 1. Earlier OS findings had blank fixed-version fields. Inspect final Trivy JSON for actual remaining affected packages; release gate stays failed. No claim of a vulnerability-free container.
- Seven Prometheus alert rules loaded, including two security alerts: RepeatedAuthenticationFailures and AbnormalRequestVolume. Frontend incorrect API configuration triggered a firing alert and subsequent rollback restored inactive status. The observed firing screenshot proves the detection mechanism; exact time-to-detection was not timed. Configured probe and rule cadence is under five minutes under normal conditions.

See FINDINGS-REGISTER.csv, raw local scanner reports in reports/security and reports/security-before, logs and screenshots in docs/evidence. Ratings are candidate assessment for this local demo, not a certified production penetration test.
