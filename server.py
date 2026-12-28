"""Local demonstration HTTP server. No authentication; bind only to localhost."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import argparse
import json
import sqlite3
from domain import initial_state, apply_action, view, DomainError

ROOT = Path(__file__).resolve().parent
MAX_BODY = 256 * 1024

class Store:
    def __init__(self, path):
        self.path = path
        with sqlite3.connect(path) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY CHECK (id=1), data TEXT NOT NULL)")
            conn.execute("INSERT OR IGNORE INTO state VALUES (1, ?)", (json.dumps(initial_state()),))

    def read(self):
        with sqlite3.connect(self.path) as conn:
            return json.loads(conn.execute("SELECT data FROM state WHERE id=1").fetchone()[0])

    def mutate(self, action):
        with sqlite3.connect(self.path) as conn:
            conn.execute("BEGIN IMMEDIATE")
            state = json.loads(conn.execute("SELECT data FROM state WHERE id=1").fetchone()[0])
            result = apply_action(state, action)
            conn.execute("UPDATE state SET data=? WHERE id=1", (json.dumps(state),))
            return result, view(state)

def handler_for(store):
    class Handler(BaseHTTPRequestHandler):
        def send_json(self, status, data):
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/api/state":
                return self.send_json(200, view(store.read()))
            if self.path in ("/", "/index.html"):
                data = (ROOT / "index.html").read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'")
                self.end_headers()
                return self.wfile.write(data)
            return self.send_json(404, {"error": "Not found"})

        def do_POST(self):
            if self.path != "/api/action":
                return self.send_json(404, {"error": "Not found"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > MAX_BODY:
                    return self.send_json(413, {"error": "Request body outside allowed size"})
                action = json.loads(self.rfile.read(length))
                if not isinstance(action, dict):
                    raise DomainError("Expected a JSON object")
                result, state = store.mutate(action)
                return self.send_json(200, {"result": result, "state": state})
            except (DomainError, ValueError, TypeError) as exc:
                return self.send_json(400, {"error": str(exc)})
            except sqlite3.Error:
                return self.send_json(503, {"error": "Database temporarily unavailable"})

    return Handler

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--db", default=str(ROOT / "demo.sqlite3"))
    args = parser.parse_args()
    store = Store(args.db)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler_for(store))
    print(f"Demo running at http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
