# Evidence checklist
Copy candidate-owned screenshots here (crop out unrelated personal files, account IDs, tokens, and private information).
- Docker services and successful job / duplicate request proof
- Database credits 99, reserved 0 and one unique ledger row; failed job three attempts and no charge
- Live Grafana dashboard (full-screen, all relevant panels)
- FrontendApiContractBroken firing screenshot and all-inactive recovery screenshot
- k6 baseline and optimized terminal results; final SQL batch spans; Redis and resource snapshot
- Before security: metrics/docs 200; studio superuser flags true
- After security: full security-test output, including 13 HTTP 200 and 27 HTTP 429
- Redacted browser network/source inspection (no bearer tokens in screenshot)
- Initial/final scan reports and scan status; GitHub Actions result screenshot, even if red due to blocked vulnerability gate
Do not upload the raw .env, Docker image tar, private customer data, or screenshots that expose personal information. Include measured rather than invented evidence.
