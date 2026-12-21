"""Stage 01 — a local HTTP service. Python 3.8+."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


def route(path):
    """根据请求路径，返回 (HTTP 状态码, 响应数据)。"""
    if path == "/health":
        return 200, {"status": "ok"}

    if path == "/orders/1":
        return 200, {"order_id": 1, "status": "created"}

    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        status, data = route(path)
        body = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), Handler) as server:
        print("Open http://127.0.0.1:8000/health  |  Ctrl+C to stop")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Stopped")
