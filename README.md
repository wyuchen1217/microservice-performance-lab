# Microservice Performance Lab

How does a request's latency change as a service approaches saturation? This lab builds a reproducible baseline before adding concurrency, replicas and tracing.

**Stage 02 · One downstream call**  
On Windows loopback, fetching stock over HTTP increased pooled p50 from 14.57 to 16.22 ms and p95 from 15.94 to 31.26 ms. These are measurements of this implementation under serial load.

[Experiment report](experiments/stage02.md) · [600 measured requests](experiments/stage02.csv) · [Stage 01 中文指南](docs/stage01.zh-CN.md)

## Reproduce the experiment

Use Python 3.10+ with the standard library. Tested on Python 3.13.17. Run from the repository root with ports 8000 and 8001 free. Stop any manually started demo servers first.

~~~sh
python check.py --exercise
python run_stage02.py --csv my-run.csv
~~~

The first command checks five Stage 01 cases. The second starts two independent processes, tests the routes, stops and restarts inventory, then benchmarks both paths. It closes its own processes on exit. Use a fresh CSV filename for each run. Omit the CSV option to run checks only.

## Inspect the services manually

In separate terminals, start each service from the project root.

| Command | Endpoint | Behavior |
| --- | --- | --- |
| `python inventory.py` | http://127.0.0.1:8001/inventory/1 | Returns a fixed stock count |
| `python order_service.py` | http://127.0.0.1:8000/orders/1/local | Calls stock() in the order process |
| Same order service | http://127.0.0.1:8000/orders/1/http | Requests inventory over loopback HTTP |

Both paths return the same order and stock. In a third terminal, run `python compare.py` for a quick console comparison. Stop inventory with Ctrl+C to observe the failure, then restart inventory to recover. Logging to interactive terminals may affect timings.

The order service also handles Stage 01 routes. GET /health checks order liveness, GET /orders/1 returns the original order and unknown routes return 404. To run Stage 01 alone, stop the order service before starting `python server.py` on port 8000.

## Roadmap

1. **Complete** · Single-service HTTP baseline and routing checks.
2. **Complete** · Downstream call cost, failure and recovery.
3. Containerize the services and compare serial and concurrent workloads.
4. Introduce replicas and compare routing policies at fixed load.
5. Trace slow requests and report p50, p95, p99, throughput and error rate.

[Experiment log template](experiments/template.md)
