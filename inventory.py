"""One product, one fixed stock count."""
from lab_http import serve


def stock():
    return {"product_id": 1, "available": 7}


def route(path):
    if path == "/inventory/1":
        return 200, stock()
    return 404, {"error": "not found"}


if __name__ == "__main__":
    serve(8001, route)
