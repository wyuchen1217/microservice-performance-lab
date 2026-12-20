"""Run against a temporary local server, independent of port 8000."""
import json
import sys
from http.client import HTTPConnection
from threading import Thread
from server import Handler, ThreadingHTTPServer

cases = [
    ("/health", 200, {"status": "ok"}),
    ("/health?probe=1", 200, {"status": "ok"}),
    ("/missing", 404, {"error": "not found"}),
    ("/orders/2", 404, {"error": "not found"}),
]
if "--exercise" in sys.argv:
    cases.append(("/orders/1", 200, {"order_id": 1, "status": "created"}))

errors = 0
with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as app:
    Thread(target=app.serve_forever, daemon=True).start()
    try:
        for path, status, expected in cases:
            client = HTTPConnection(*app.server_address, timeout=3)
            try:
                client.request("GET", path)
                response = client.getresponse()
                actual = json.loads(response.read())
                if response.status == status and actual == expected:
                    print("PASS", path)
                else:
                    print("FAIL", path, "expected", status, expected,
                          "got", response.status, actual)
                    errors += 1
            finally:
                client.close()
    finally:
        app.shutdown()
print(f"{len(cases) - errors}/{len(cases)} passed")
sys.exit(int(errors > 0))
