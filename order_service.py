"""Compare an in-process lookup with one HTTP call to inventory."""
import json
from http.client import HTTPConnection, HTTPException

from inventory import stock
from lab_http import serve
from server import route as stage01_route


def fetch_stock():
    client = HTTPConnection("127.0.0.1", 8001, timeout=1)
    try:
        client.request("GET", "/inventory/1")
        response = client.getresponse()
        if response.status != 200:
            raise ValueError("inventory request failed")
        data = json.loads(response.read())
        if (not isinstance(data, dict) or data.get("product_id") != 1
                or type(data.get("available")) is not int):
            raise ValueError("unexpected inventory data")
        return data
    finally:
        client.close()


def route(path):
    if path == "/orders/1/local":
        inventory = stock()
    elif path == "/orders/1/http":
        try:
            inventory = fetch_stock()
        except TimeoutError:
            return 504, {"error": "inventory timeout"}
        except (OSError, HTTPException, ValueError):
            return 502, {"error": "inventory unavailable"}
    else:
        return stage01_route(path)

    _, order = stage01_route("/orders/1")
    return 200, {**order, "inventory": inventory}


if __name__ == "__main__":
    serve(8000, route)
