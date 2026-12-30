"""End-to-end Stage 02 checks and optional serial measurements."""
import argparse
import csv
import json
import subprocess
import sys
from contextlib import contextmanager
from http.client import HTTPConnection
from math import ceil
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch

import compare
import order_service

ROOT = Path(__file__).resolve().parent
ORDER = {"order_id": 1, "status": "created"}
STOCK = {"product_id": 1, "available": 7}
FULL = {**ORDER, "inventory": STOCK}
MISSING = {"error": "not found"}


@contextmanager
def running(script):
    # Only stop children we started. Leave existing services untouched.
    child = subprocess.Popen([sys.executable, "-B", str(ROOT / script)],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             text=True)
    try:
        if not child.stdout.readline().startswith("Listening on "):
            raise SystemExit(f"Cannot start {script}. Check ports 8000 and 8001.")
        yield
    finally:
        if child.poll() is None:
            child.terminate()
        child.wait()
        child.stdout.close()


def check(path, expected, port=8000):
    client = HTTPConnection("127.0.0.1", port, timeout=4)
    try:
        start = perf_counter()
        client.request("GET", path)
        response = client.getresponse()
        actual = (response.status, json.loads(response.read()))
        elapsed = (perf_counter() - start) * 1000
        if actual not in expected:
            raise AssertionError((path, actual, expected))
        print(f"PASS {port}{path} {actual[0]} ({elapsed:.2f} ms)")
    finally:
        client.close()


def benchmark(writer):
    writer.writerow(["trial", "pair", "position", "mode", "latency_ms"])
    for trial in range(1, 4):
        samples = {"local": [], "http": []}
        for i in range(110):
            modes = ("local", "http") if i % 2 == 0 else ("http", "local")
            for position, mode in enumerate(modes, 1):
                ms = compare.measure(mode)
                if i >= 10:
                    samples[mode].append(ms)
                    writer.writerow([trial, i - 9, position, mode, f"{ms:.6f}"])
        for mode, values in samples.items():
            p95 = sorted(values)[ceil(.95 * len(values)) - 1]
            print(f"{trial} {mode} p50={median(values):.3f} p95={p95:.3f} ms")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="also benchmark to a new file")
    args = parser.parse_args()
    for exc, code in [(TimeoutError, 504), (ConnectionRefusedError, 502)]:
        with patch.object(order_service, "fetch_stock", side_effect=exc):
            if order_service.route("/orders/1/http")[0] != code:
                raise AssertionError(exc)
            print(f"PASS simulated {exc.__name__} -> {code}")
    with running("order_service.py"):
        with running("inventory.py"):
            check("/inventory/1", [(200, STOCK)], 8001)
            check("/inventory/2", [(404, MISSING)], 8001)
            check("/orders/1", [(200, ORDER)])
            check("/orders/2", [(404, MISSING)])
            check("/orders/1/local", [(200, FULL)])
            check("/orders/1/http?probe=1", [(200, FULL)])
        print("Inventory offline")
        check("/health", [(200, {"status": "ok"})])
        check("/orders/1/local", [(200, FULL)])
        check("/orders/1/http", [(502, {"error": "inventory unavailable"}),
                                 (504, {"error": "inventory timeout"})])
        with running("inventory.py"):
            print("Inventory restarted")
            check("/orders/1/http", [(200, FULL)])
            if args.csv:
                with args.csv.open("x", newline="", encoding="utf-8") as out:
                    benchmark(csv.writer(out, lineterminator="\n"))


if __name__ == "__main__":
    main()
