# Stage 02 | What does one inventory call cost?

**31 December 2026** · Windows 11 build 26300 · Python 3.13.17 x64 · Core Ultra 9 275HX, 24 logical processors visible. Local execution environment on the project host. Stage 01 base `3b9069b`. The service and benchmark sources are versioned alongside this report.

## Result

With one request in flight, the gap between the two p50 values was **1.65 ms**. The gap between the p95 values was **15.32 ms**. Looking only at the median would hide the larger difference among slow requests.

| Trial | Local p50 (ms) | HTTP p50 (ms) | Local p95 (ms) | HTTP p95 (ms) |
| --- | ---: | ---: | ---: | ---: |
| 1 | 14.64 | 16.18 | 15.91 | 31.26 |
| 2 | 14.38 | 16.28 | 16.09 | 31.14 |
| 3 | 14.69 | 16.23 | 15.91 | 31.40 |
| Pooled | 14.57 | 16.22 | 15.94 | 31.26 |

All 600 measured requests returned HTTP 200 and the expected JSON. No measurement errors or timeouts occurred. The injected failure below was separate. [Raw samples](stage02.csv) include trial, pair, position within pair, mode and elapsed milliseconds.

## Method

Run `python run_stage02.py --csv my-run.csv` with both ports free. The runner suppresses server access logs, validates responses and aborts on unexpected data. Use only complete runs with 600 measured rows.

- The client always sends an HTTP GET to the order service on port 8000. Both routes return order 1 with product 1 and seven units available.
- The local route executes stock() in the order process. The HTTP route opens another connection to the inventory process on port 8001, reads JSON and validates the stock fields.
- Three consecutive trials per run. Each trial uses 10 warm-up pairs and 100 measured pairs. The first mode alternates each pair. Serial closed-loop requests, no target arrival rate or think time. Each request opens a new connection.
- The timer uses perf_counter_ns from just before sending the request through reading the full response. Client-side JSON validation is outside the timer. Socket timeouts are 4 s on the client and 1 s on the downstream connection.
- p50 is the sample median. p95 is the sorted observation at one-based rank ceil(0.95 n). Pooled values use all 300 observations per mode. Subtracting percentiles compares distributions, it does not estimate the extra time for each individual request.

## Failure and recovery

The runner stopped only inventory and kept the order process alive. GET /health and GET /orders/1/local both returned 200. GET /orders/1/http returned 504 after 1028 ms. After inventory restarted, the same HTTP route returned 200 without restarting orders.

The order process imports its own copy of the stock function. Local success says nothing about live inventory availability. In this implementation a timeout maps to 504, while an immediate connection refusal maps to 502. Separate simulated checks exercise both branches.

## Interpretation and limits

The extra call includes TCP setup, HTTP parsing, thread scheduling, JSON conversion and validation. Loopback keeps both processes on one host. The clustering near 16 and 31 ms warrants checking scheduling and runtime effects before attributing the difference to networking. No individual component was timed separately.

This serial experiment does not establish saturation, concurrent throughput, or behavior across hosts. In Stage 03, keep the payload fixed, establish a new containerized serial baseline, then increase concurrency and track latency, successful requests per second and errors.
