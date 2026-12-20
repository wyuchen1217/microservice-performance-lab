# Experiment log

- Question and hypothesis
- Commit, OS, Python version and hardware
- Setup and exact commands
- Variable changed and conditions held constant
- Expected and observed behavior

## For load experiments

Document the request mix, arrival rate, concurrency, warm-up, measurement window, timeout and number of trials. Use one row per trial. Report latency for successful requests and count errors and timeouts separately.

| Run | Policy | Requests | Errors | Timeouts | Successful req/s | p50 ms | p95 ms | p99 ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |

## Interpretation

What changed? Which other explanations remain plausible? What would you test next?
