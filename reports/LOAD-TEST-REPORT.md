# Load-test report — observed 29 Dec 2026
## Environment and method
Local Windows 11, Docker Desktop Linux engine, WSL 2 x86_64. Docker 29.5.3, Compose 5.1.4, Celery 5.5.3, PostgreSQL 16 alpine, Redis 7 alpine, k6 1.0.0 container. Docker stats showed a shared 5.693 GiB memory limit; exact CPU allocation was not recorded in the supplied evidence (record current docker info alongside submission). Both tests used 50 VUs, one POST per VU, the same synthetic demo-b account, unique idempotency keys, internal Docker API address, 30-second simulated jobs. No actual generation charges. Test script: tests/load-test.js; raw k6 summaries: tests/baseline-results.json and tests/optimized-results.json. This benchmark predates Nginx hardening and dependency upgrades; it is not a final edge-inclusive benchmark.

| Observed metric | Baseline | Optimized |
|---|---:|---:|
| Concurrent VUs | 50 | 50 |
| HTTP jobs accepted | 50/50 | 50/50 |
| Failed requests | 0% | 0% |
| Avg request latency | 612.13 ms | 1.65 s |
| P95 request latency | 741.08 ms | 2.18 s |
| API request throughput | 65.204/s | 22.004/s |
| Terminal successful jobs | 50 | 50 |
| End-to-end batch span (last updated minus first created) | 753.31 s | 212.73 s |
| Worker concurrency | 2 | 8 |
| Queued job redispatch interval | 120s | 5 min |

Total batch span reduced 71.76% (3.54x faster), and both runs had no failed jobs. Baseline passed the k6 P95 <2s threshold; optimized run failed the latency threshold although every request was accepted. No unsupported claim that API performance improved.

## Queue behaviour and bottleneck
Baseline observed 102 Redis ready messages during a 50-job batch, suggesting redundant dispatches as jobs waited beyond two minutes. Database snapshots: 22 succeeded, 26 queued, 2 running; later 26 succeeded, 22 queued, 2 running. Eventually all 50 succeeded. At one snapshot worker CPU was 0.09% and memory 87.79 MiB, consistent with a sleep-based simulation rather than measured CPU saturation. Eight worker processes and a longer queued redelivery interval were introduced between tests. Optimized run reached 50 succeeded with zero Redis ready messages at final observation. No comparable peak Redis count was measured for optimized run, so reduction in peak queue messages is not claimed.

## Interpretation and next steps
Background service capacity was the observed bottleneck; changing both parameters at once prevents attributing the improvement to a single factor. API latency regressed; database credit-row locking, connection setup, scheduler/resource contention are plausible but unverified. Repeat isolated tests with 2/4/8 workers, distinct accounts, connection pooling, and resource metrics before choosing concurrency. Longer redelivery gives queued jobs time to be processed but delays recovery of silently lost queue messages. Use measured results, not theoretical throughput, for scaling. 
