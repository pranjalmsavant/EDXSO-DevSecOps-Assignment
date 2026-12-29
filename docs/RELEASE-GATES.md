# Security release gates
Local: run `powershell -ExecutionPolicy Bypass -File .\scripts\security-scan.ps1`.
The script scans Git-visible source excluding ignored environment secrets; CI additionally scans Git history. Python dependency audit and container scan fetch current vulnerability data. Reports are saved under reports/security. Inspect the raw results and scanner failures; a failed download is not a clean scan. No real secrets should be inserted for testing.

| Check | Blocks release | Warning / limitation |
|---|---|---|
| Git secret scan | Any detected credential or scan error | Review possible false positives; use narrowly documented exclusions |
| Python dependencies | Any reported vulnerable dependency or scan error | Upgrade and retest; document exceptions before deployment |
| Image vulnerability scan | Any HIGH or CRITICAL vulnerability, even without fix; scan error | LOW and MEDIUM are outside this gate, track separately |
| Syntax | Invalid Python | Syntax pass is not proof of application behavior |
| Manual verification | Failed smoke/credit/authorization/recovery tests; missing evidence | Local demo has no production environment |
| Deployment | No production release in this project | Require protected main and passing required checks before a future production deployment |

CI runs on pushes and pull requests with read-only repository permissions. A workflow failure does not itself enforce branch protection; configure required checks in GitHub where available. It builds the app image and performs checks but does not deploy to an external cloud. The two security Prometheus alerts are RepeatedAuthenticationFailures and AbnormalRequestVolume. Rate-limited edge requests are logged by Nginx rather than included in API counters; production monitoring should ingest edge metrics and route alerts to an on-call channel. A new critical dependency finding blocks CI and requires owner review.
