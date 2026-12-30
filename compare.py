"""Serial comparison. Start inventory.py and order_service.py first."""
import json
from http.client import HTTPConnection
from math import ceil
from statistics import median
from time import perf_counter_ns


def measure(mode):
    client = HTTPConnection("127.0.0.1", 8000, timeout=4)
    try:
        start = perf_counter_ns()
        client.request("GET", "/orders/1/" + mode)
        response = client.getresponse()
        body = response.read()
        ms = (perf_counter_ns() - start) / 1_000_000
        expected = {"order_id": 1, "status": "created",
                    "inventory": {"product_id": 1, "available": 7}}
        if response.status != 200 or json.loads(body) != expected:
            raise SystemExit(f"Invalid {mode} response: {response.status} {body!r}")
        return ms
    finally:
        client.close()


if __name__ == "__main__":
    for trial in range(1, 4):
        samples = {"local": [], "http": []}
        for i in range(110):
            modes = ("local", "http") if i % 2 == 0 else ("http", "local")
            for mode in modes:
                ms = measure(mode)
                if i >= 10:
                    samples[mode].append(ms)
        for mode, values in samples.items():
            p95 = sorted(values)[ceil(.95 * len(values)) - 1]
            print(f"{trial} {mode:5} n={len(values)} p50={median(values):.3f} ms p95={p95:.3f} ms")
