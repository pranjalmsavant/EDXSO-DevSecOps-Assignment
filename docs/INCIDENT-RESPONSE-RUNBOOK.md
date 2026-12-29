# Incident response runbook
1. Triage: acknowledge alert, record UTC/IST, affected endpoints, recent releases, and job IDs. Confirm whether failure is application, edge, queue, worker, database or frontend configuration.
2. Contain: block abusive traffic at edge, revoke affected tokens, pause new job submissions if credit integrity is uncertain; do not delete queues or database volumes. For wrong frontend API configuration, restore known-good same-origin /api.
3. Preserve evidence: export redacted JSON request/worker logs and Prometheus alert timeline, Git commit and deployment metadata; restrict evidence access, never copy secrets.
4. Remediate: review source, change configuration, fix permissions or dependency, rebuild, run local smoke, row isolation and security scans. For token exposure, rotate affected credentials and review audit records.
5. Recover: verify probe, queue, worker, successful generation and credit ledger; reconcile stuck reservations and confirm alert clears. Use unique refund keys and review refunds with finance; no paid credits in demo.
6. Communicate: incident commander assigns owners, shares initial impact and updates, obtains support/finance confirmation, writes blameless postmortem and assigns corrective actions. Avoid publishing personal data or secrets.
