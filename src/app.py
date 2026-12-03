import json
import math
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from src.calculator import add


def get_response(path):
    url = urlparse(path)

    if url.path == "/health":
        return 200, {"status": "ok"}

    if url.path == "/add":
        params = parse_qs(url.query)

        try:
            a = float(params["a"][0])
            b = float(params["b"][0])
            result = add(a, b)

            if not math.isfinite(result):
                raise ValueError
        except (KeyError, ValueError):
            return 400, {"error": "Invalid numbers"}

        if result == int(result):
            result = int(result)

        return 200, {"result": result}

    return 404, {"error": "Not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, body = get_response(self.path)
        data = json.dumps(body).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
