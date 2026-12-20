# Microservice Performance Lab

How does a request's latency change as a service approaches saturation? This lab starts with one local HTTP server and builds toward repeatable experiments with service replicas, routing policies and distributed traces.

**Stage 01 · HTTP routing** — A standard-library Python service, four baseline checks and one open exercise. No third-party dependencies or cloud resources required.

## Run locally

Use Python 3.8 or newer. On Windows, substitute `py` for `python` if needed. On Linux or macOS, use `python3`.

```sh
python check.py
python server.py
```

Open <http://127.0.0.1:8000/health> or run `curl -i http://127.0.0.1:8000/health` in a second terminal. In Windows PowerShell use `curl.exe`. Stop the server with Ctrl+C. This demo listens on loopback only.

## First exercise

Edit `route()` in [server.py](server.py). Keep the fallback for unknown paths. Restart the server after editing to see changes in your browser.

| GET path | Starter | Target |
| --- | --- | --- |
| `/health` | 200 | 200 · `{"status": "ok"}` |
| `/orders/1` | 404 | 200 · `{"order_id": 1, "status": "created"}` |
| `/orders/2` | 404 | 404 · `{"error": "not found"}` |

Run `python check.py --exercise`. The fifth check intentionally fails until you implement the order route. Both check modes start a temporary server on a free port.

[中文实验指南](docs/stage01.zh-CN.md) · [Experiment log template](experiments/template.md)

## Roadmap

1. Establish the single-service HTTP baseline.
2. Add an inventory service and measure the cost of a downstream call.
3. Containerize services and compare serial and concurrent workloads.
4. Introduce replicas and compare routing policies under fixed load.
5. Trace slow requests and report p50, p95, p99, throughput and error rate.

The current checks verify behavior only. No performance measurements have been collected yet.
