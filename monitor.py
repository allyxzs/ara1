"""ARA 1: private local performance dashboard."""
from __future__ import annotations

import argparse
import json
import platform
import threading
import time
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import psutil

ROOT = Path(__file__).resolve().parent / "web"
MIME = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".svg": "image/svg+xml"}
_lock = threading.Lock()
_last_net = psutil.net_io_counters()
_last_time = time.monotonic()
psutil.cpu_percent(interval=None)


def gb(value: int) -> float:
    return round(value / 1024 ** 3, 2)


def metrics() -> dict:
    global _last_net, _last_time
    cpu = psutil.cpu_percent(interval=None)
    cores = psutil.cpu_percent(interval=None, percpu=True)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(Path.home().anchor or "/")
    now = time.monotonic()
    net = psutil.net_io_counters()
    with _lock:
        elapsed = max(now - _last_time, 0.001)
        down = max(0, net.bytes_recv - _last_net.bytes_recv) / elapsed
        up = max(0, net.bytes_sent - _last_net.bytes_sent) / elapsed
        _last_net, _last_time = net, now
    processes = []
    for proc in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            info = proc.info
            processes.append({"pid": info["pid"], "name": info["name"] or "Processo", "memory_mb": round(info["memory_info"].rss / 1048576, 1) if info["memory_info"] else 0})
        except (psutil.NoSuchProcess, psutil.AccessDenied, AttributeError):
            continue
    processes.sort(key=lambda p: p["memory_mb"], reverse=True)
    try:
        battery = psutil.sensors_battery()
    except (OSError, NotImplementedError):
        battery = None
    return {
        "timestamp": datetime.now().astimezone().isoformat(timespec="seconds"),
        "hostname": platform.node() or "Máquina local",
        "system": f"{platform.system()} {platform.release()}",
        "uptime_seconds": max(0, int(time.time() - psutil.boot_time())),
        "cpu": {"percent": cpu, "cores": cores, "logical_count": psutil.cpu_count() or 0},
        "memory": {"percent": mem.percent, "used_gb": gb(mem.used), "total_gb": gb(mem.total)},
        "disk": {"percent": disk.percent, "used_gb": gb(disk.used), "total_gb": gb(disk.total)},
        "network": {"down_bps": round(down), "up_bps": round(up), "sent_gb": gb(net.bytes_sent), "received_gb": gb(net.bytes_recv)},
        "battery": None if battery is None else {"percent": battery.percent, "plugged": battery.power_plugged},
        "processes": processes[:8],
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlsplit(self.path).path
        if route == "/api/metrics":
            try:
                data = json.dumps(metrics(), ensure_ascii=False).encode("utf-8")
                self.reply(200, "application/json; charset=utf-8", data)
            except Exception as exc:
                self.reply(500, "application/json; charset=utf-8", json.dumps({"error": str(exc)}).encode())
            return
        pages = {"/": "index.html", "/styles.css": "styles.css", "/app.js": "app.js", "/logo.svg": "logo.svg"}
        filename = pages.get(route)
        if filename is None:
            self.reply(404, "text/plain", b"Not found")
            return
        path = ROOT / filename
        self.reply(200, MIME.get(path.suffix, "application/octet-stream"), path.read_bytes())

    def reply(self, status: int, content_type: str, body: bytes):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; object-src 'none'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def main():
    parser = argparse.ArgumentParser(description="ARA 1 · monitor local")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-open", action="store_true", help="não abre o navegador automaticamente")
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    address = f"http://127.0.0.1:{server.server_port}"
    print(f"ARA 1 está em {address} · Ctrl+C para encerrar")
    if not args.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(address)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando ARA 1...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
