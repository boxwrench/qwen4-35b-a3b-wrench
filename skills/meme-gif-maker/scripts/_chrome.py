"""Minimal headless-Chrome driver (stdlib only): WebSocket + CDP client, Chrome launcher, static file server.
Trimmed from the Inkling bench harness (bench-suite-local/lighthouse/check_lighthouse.py) for the meme-gif-maker skill."""
import argparse
import base64
import json
import mimetypes
import os
import shutil
import select
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
VIEWPORT = {"width": 1280, "height": 720}
NAV_TIMEOUT_MS = 30_000
CDP_TIMEOUT_MS = 60_000
CHROME_START_TIMEOUT_MS = 30_000
class WebSocket:
    """Minimal RFC 6455 client for the Chrome DevTools endpoint (text frames, masked sends)."""

    def __init__(self, url, timeout=30):
        rest = url.split("://", 1)[1]
        hostport, path = rest.split("/", 1)
        host, port = hostport.rsplit(":", 1)
        self.sock = socket.create_connection((host, int(port)), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode()
        request = (
            f"GET /{path} HTTP/1.1\r\nHost: {hostport}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(request.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("closed during WebSocket handshake")
            buf += chunk
        header, rest = buf.split(b"\r\n\r\n", 1)
        status = header.split(b"\r\n", 1)[0].decode("latin-1")
        if "101" not in status:
            raise ConnectionError(f"WebSocket handshake failed: {status}")
        self.buf = rest

    def _recv_exact(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("WebSocket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv_frame(self):
        header = self._recv_exact(2)
        b1, b2 = header[0], header[1]
        fin = bool(b1 & 0x80)
        opcode = b1 & 0x0F
        masked = bool(b2 & 0x80)
        length = b2 & 0x7F
        if length == 126:
            length = struct.unpack(">H", self._recv_exact(2))[0]
        elif length == 127:
            length = struct.unpack(">Q", self._recv_exact(8))[0]
        mask = self._recv_exact(4) if masked else None
        payload = self._recv_exact(length)
        if mask:
            payload = bytes(byte ^ mask[i % 4] for i, byte in enumerate(payload))
        return fin, opcode, payload

    def send_frame(self, opcode, payload):
        header = bytes([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header += bytes([0x80 | n])
        elif n < 65536:
            header += bytes([0x80 | 126]) + struct.pack(">H", n)
        else:
            header += bytes([0x80 | 127]) + struct.pack(">Q", n)
        mask = os.urandom(4)
        masked = bytes(byte ^ mask[i % 4] for i, byte in enumerate(payload))
        self.sock.sendall(header + mask + masked)

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


class CDP:
    """Chrome DevTools protocol client with a background reader thread."""

    def __init__(self, url):
        self.ws = WebSocket(url)
        self.next_id = 1
        self.responses = {}
        self.lock = threading.Condition()
        self.listeners = {}
        self.closed = False
        self.thread = threading.Thread(target=self._read_loop, daemon=True)
        self.thread.start()

    def _read_loop(self):
        while not self.closed:
            try:
                fin, opcode, payload = self.ws.recv_frame()
            except TimeoutError:
                continue
            except Exception:
                self._close()
                return
            if opcode == 0x1:
                message = json.loads(payload.decode("utf-8"))
                if "id" in message:
                    with self.lock:
                        self.responses[message["id"]] = message
                        self.lock.notify_all()
                elif "method" in message:
                    for handler in list(self.listeners.get(message["method"], [])):
                        try:
                            handler(message.get("params") or {})
                        except Exception:
                            pass
            elif opcode == 0x8:
                self._close()
                return
            elif opcode == 0x9:
                try:
                    self.ws.send_frame(0xA, payload)
                except Exception:
                    self._close()
                    return

    def _close(self):
        with self.lock:
            self.closed = True
            self.lock.notify_all()

    def on(self, method, handler):
        self.listeners.setdefault(method, []).append(handler)

    def send(self, method, params=None, session_id=None, timeout=CDP_TIMEOUT_MS):
        with self.lock:
            if self.closed:
                raise ConnectionError("CDP closed")
            message_id = self.next_id
            self.next_id += 1
        message = {"id": message_id, "method": method, "params": params or {}}
        if session_id:
            message["sessionId"] = session_id
        self.ws.send_frame(0x1, json.dumps(message).encode())
        deadline = time.time() + timeout / 1000.0
        with self.lock:
            while message_id not in self.responses:
                remaining = deadline - time.time()
                if remaining <= 0 or self.closed:
                    raise TimeoutError(f"{method} timed out after {timeout}ms")
                self.lock.wait(remaining)
            message = self.responses.pop(message_id)
        if "error" in message:
            error = message["error"]
            raise RuntimeError(f"{method}: {error.get('message')} {error.get('data', '')}".strip())
        return message.get("result", {})

    def close(self):
        self._close()
        self.ws.close()


# --------------------------------------------------------------------------- chrome
def find_chrome():
    candidates = []
    for env in ("CHROME_PATH", "CHROME_BIN", "GOOGLE_CHROME_BIN"):
        if os.environ.get(env):
            candidates.append(os.environ[env])
    candidates += [
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
    ]
    for candidate in candidates:
        if candidate and os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    raise RuntimeError("Google Chrome not found; set CHROME_PATH")


def launch_chrome(executable, profile_dir):
    args = [
        executable,
        "--headless=new",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu-sandbox",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-background-networking",
        "--disable-background-timer-throttling",
        "--disable-backgrounding-occluded-windows",
        "--disable-renderer-backgrounding",
        "--disable-sync",
        "--disable-default-apps",
        "--disable-component-update",
        "--disable-client-side-phishing-detection",
        "--disable-breakpad",
        "--metrics-recording-only",
        "--mute-audio",
        "--hide-scrollbars",
        f"--window-size={VIEWPORT['width']},{VIEWPORT['height']}",
        "--use-gl=angle",
        "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader",
        "--ignore-gpu-blocklist",
        "--remote-allow-origins=*",
        f"--user-data-dir={profile_dir}",
        "--remote-debugging-port=0",
        "about:blank",
    ]
    child = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    deadline = time.time() + CHROME_START_TIMEOUT_MS / 1000.0
    stderr = b""
    while time.time() < deadline:
        if not select.select([child.stderr], [], [], 0.1)[0]:
            if child.poll() is not None: break
            continue
        line = child.stderr.readline()
        if not line:
            if child.poll() is not None:
                break
            time.sleep(0.05)
            continue
        stderr += line
        text = line.decode("utf-8", "replace")
        if "DevTools listening on " in text:
            url = text.split("DevTools listening on ", 1)[1].strip()
            return child, url
    try:
        os.killpg(os.getpgid(child.pid), 15)
    except OSError:
        pass
    raise RuntimeError("Chrome did not print a DevTools URL:\n" + stderr.decode("utf-8", "replace")[-2000:])


def kill_chrome(child):
    if not child:
        return
    try:
        os.killpg(os.getpgid(child.pid), 15)
    except OSError:
        try:
            child.terminate()
        except OSError:
            pass
    try:
        child.wait(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(child.pid), 9)
        except OSError:
            pass


# --------------------------------------------------------------------------- http server
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        if path.endswith("/"):
            path += "index.html"
        file_path = (self.root / path.lstrip("/")).resolve()
        if file_path != self.root and self.root not in file_path.parents:
            self.send_error(403)
            return
        if not file_path.is_file():
            self.send_error(404)
            return
        data = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(str(file_path))[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def start_server(root):
    handler = type("BoundHandler", (Handler,), {"root": Path(root).resolve()})
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


# --------------------------------------------------------------------------- page analysis
def evaluate(cdp, session_id, expression, await_promise=False, timeout=CDP_TIMEOUT_MS):
    result = cdp.send(
        "Runtime.evaluate",
        {"expression": expression, "returnByValue": True, "awaitPromise": await_promise},
        session_id,
        timeout,
    )
    if result.get("exceptionDetails"):
        raise RuntimeError(result["exceptionDetails"].get("text", "evaluation failed"))
    return result.get("result", {}).get("value")


def screenshot(cdp, session_id):
    result = cdp.send(
        "Page.captureScreenshot",
        {"format": "png", "fromSurface": True, "captureBeyondViewport": False},
        session_id,
    )
    return base64.b64decode(result["data"])


