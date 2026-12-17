import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from engine import fifo, lru, clock, optimal
from multiprog import simulate
from thrashing import detect_thrashing, thrashing_summary

BASE = Path(__file__).parent
ALGOS = {"FIFO": fifo, "LRU": lru, "Clock": clock, "Optimal": optimal}
PORT = 8000


def run_all(refs, frames):
    out = {}
    for name, algo in ALGOS.items():
        faults, log = algo(refs, frames)
        results = detect_thrashing(refs, log, frames)
        flagged, pct = thrashing_summary(results)
        out[name] = {
            "faults": faults,
            "hits": len(refs) - faults,
            "hit_rate": round(100 * (len(refs) - faults) / len(refs), 1),
            "log": log,
            "windows": len(results),
            "flagged": flagged,
            "thrashing_pct": round(pct, 1),
        }
    return {"requests": refs, "frames": frames, "algorithms": out}


def parse_refs(text):
    parts = text.replace(",", " ").split()
    try:
        refs = [int(p) for p in parts]
    except ValueError:
        raise ValueError("Page numbers must be whole numbers, like: 7 0 1 2")
    if not refs:
        raise ValueError("Enter at least one page number.")
    if len(refs) > 200:
        raise ValueError("Maximum 200 requests.")
    if any(r < 0 for r in refs):
        raise ValueError("Page numbers must be 0 or higher.")
    return refs


def parse_frames(text):
    try:
        frames = int(text)
    except ValueError:
        frames = 0
    if not 1 <= frames <= 20:
        raise ValueError("Frames must be a whole number between 1 and 20.")
    return frames


class Handler(BaseHTTPRequestHandler):
    def send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)

        if url.path == "/":
            body = (BASE / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif url.path == "/api/run":
            query = parse_qs(url.query, keep_blank_values=True)
            try:
                refs = parse_refs(query.get("refs", [""])[0])
                frames = parse_frames(query.get("frames", ["3"])[0])
                self.send_json(200, run_all(refs, frames))
            except ValueError as e:
                self.send_json(400, {"error": str(e)})

        elif url.path == "/api/thrash":
            query = parse_qs(url.query)
            try:
                procs = int(query.get("procs", ["3"])[0])
                frames = int(query.get("frames", ["8"])[0])
            except ValueError:
                procs = frames = 0
            if 1 <= procs <= 8 and frames in (8, 16):
                self.send_json(200, simulate(procs, frames))
            else:
                self.send_json(400, {"error": "Use 1-8 processes and 8 or 16 frames."})

        else:
            self.send_json(404, {"error": "Not found"})

    def log_message(self, format, *args):
        pass   # keep the terminal quiet


if __name__ == "__main__":
    print(f"Server running at http://localhost:{PORT}  (Ctrl+C to stop)")
    HTTPServer(("localhost", PORT), Handler).serve_forever()