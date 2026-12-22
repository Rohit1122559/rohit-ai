"""ROHIT AI Companion: localhost-only status test server."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/status":
            self.send_error(404)
            return

        body = json.dumps({
            "app": "ROHIT AI",
            "status": "online",
            "mode": "localhost-only",
            "actions_enabled": False
        }).encode()

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print("ROHIT AI status server: http://127.0.0.1:8765/status")
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
