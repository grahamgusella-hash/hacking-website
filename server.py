"""Local-only HEX//LAB HTTP training server. Python 3.8+, no dependencies."""
import argparse
import ipaddress
import json
import threading
from collections import deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import secrets

ROOT = Path(__file__).resolve().parent
EVENTS = deque(maxlen=100)
LOCK = threading.Lock()
TOKEN = secrets.token_urlsafe(24)

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, kind="application/json", cookie=None):
        body = data if isinstance(data, bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()
        self.wfile.write(body)

    def record(self, path, status, outcome):
        with LOCK:
            EVENTS.appendleft({"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "method": self.command, "path": path, "status": status, "outcome": outcome})

    def authorized(self):
        return secrets.compare_digest(self.headers.get("Cookie", ""), "lab_session=" + TOKEN)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in ("/", "/monitor"):
            return self.reply(200, (ROOT / "monitor.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/simulator":
            return self.reply(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/events":
            if not self.authorized():
                return self.reply(401, {"error": "Unlock the monitor first"})
            with LOCK:
                events = list(EVENTS)
            return self.reply(200, events)
        if path == "/lab/health":
            self.record(path, 200, "Connectivity confirmed")
            return self.reply(200, {"ok": True, "lab": "HEX//LAB"})
        if path == "/lab/challenge":
            passed = self.headers.get("X-Lab-Test") == "NVME-TRAINING"
            status = 200 if passed else 403
            self.record(path, status, "Training challenge passed" if passed else "Training challenge rejected")
            return self.reply(status, {"passed": passed, "message": "Training marker verified" if passed else "Training marker missing or incorrect"})
        if path == "/lab/protected":
            allowed = self.authorized()
            status = 200 if allowed else 401
            self.record(path, status, "Authorized session accepted" if allowed else "Access control blocked request")
            return self.reply(status, {"authorized": allowed})
        self.record("/unknown", 404, "Unknown route")
        return self.reply(404, {"error": "Not found"})

    def do_POST(self):
        path = urlsplit(self.path).path
        if path != "/api/login":
            return self.reply(404, {"error": "Not found"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 1024:
                return self.reply(400, {"error": "Invalid request"})
            data = json.loads(self.rfile.read(length))
            valid = isinstance(data, dict) and data.get("password") == "NVME"
        except (ValueError, UnicodeError):
            return self.reply(400, {"error": "Invalid request"})
        if not valid:
            return self.reply(403, {"error": "Access denied"})
        self.reply(200, {"ok": True}, cookie="lab_session=" + TOKEN + "; HttpOnly; SameSite=Strict; Path=/")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bind", default="127.0.0.1", help="Loopback or private host-only adapter IPv4 address")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    ip = ipaddress.IPv4Address(args.bind)
    networks = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8")]
    if not any(ip in network for network in networks):
        parser.error("Use loopback or a private host-only adapter address, never a public or wildcard bind.")
    print(f"HEX//LAB running at http://{args.bind}:{args.port}", flush=True)
    ThreadingHTTPServer((args.bind, args.port), Handler).serve_forever()
