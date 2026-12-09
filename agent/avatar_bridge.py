"""Ponte HTTP local para um avatar Unity. Não envia dados para a internet."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from time import time


class AvatarBridge:
    def __init__(self, host="127.0.0.1", port=8765):
        self._lock = threading.Lock()
        self._state = {"state": "idle", "text": "", "updated_at": time()}
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.split("?")[0] != "/state":
                    self.send_error(404)
                    return
                with owner._lock:
                    payload = json.dumps(owner._state, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, format, *args):
                pass

        self.server = ThreadingHTTPServer((host, port), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def set_state(self, state, text=""):
        if state not in ("idle", "listening", "thinking", "talking", "error"):
            raise ValueError("Estado inválido do avatar")
        with self._lock:
            self._state = {"state": state, "text": text[:500], "updated_at": time()}

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
