"""Serve the browser-based Tic-Tac-Toe game on 0.0.0.0 and expose it publicly."""

from __future__ import annotations

import argparse
import functools
import http.server
import os
import re
import shutil
import socket
import socketserver
import subprocess
import threading
import urllib.request

HOST = "0.0.0.0"
DEFAULT_PORT = 8000
WEB_DIR = os.path.dirname(os.path.abspath(__file__))

TUNNEL_PROVIDERS = {
    "localhost.run": re.compile(r"https://[a-zA-Z0-9.-]+\.lhr\.life"),
    "localtunnel": re.compile(r"https://[a-zA-Z0-9.-]+\.loca\.lt"),
    "cloudflared": re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com"),
}


class ReusableThreadingTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def get_lan_ip() -> str:
    """Return the local network IPv4 address for this machine."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def get_public_ip() -> str | None:
    """Fetch this machine's public IPv4 address."""
    try:
        with urllib.request.urlopen("https://api.ipify.org", timeout=3) as resp:
            return resp.read().decode("utf-8").strip() or None
    except Exception:
        return None


def _build_tunnel_command(provider: str, port: int) -> list[str] | None:
    if provider == "localhost.run":
        ssh = shutil.which("ssh")
        if not ssh:
            return None
        return [
            ssh,
            "-o", "StrictHostKeyChecking=no",
            "-o", "BatchMode=yes",
            "-o", "ServerAliveInterval=30",
            "-R", f"80:127.0.0.1:{port}",
            "nokey@localhost.run",
        ]

    if provider == "localtunnel":
        lt = shutil.which("lt") or "/opt/homebrew/bin/lt"
        if not os.path.exists(lt):
            return None
        return [lt, "--port", str(port)]

    if provider == "cloudflared":
        cf = shutil.which("cloudflared") or "/opt/homebrew/bin/cloudflared"
        if not os.path.exists(cf):
            return None
        return [cf, "tunnel", "--url", f"http://127.0.0.1:{port}", "--no-autoupdate", "--protocol", "http2"]

    return None


def start_tunnel(port: int, provider: str = "localhost.run") -> subprocess.Popen[str] | None:
    """Start a public HTTPS tunnel pointing at 127.0.0.1:port."""
    cmd = _build_tunnel_command(provider, port)
    if not cmd:
        print(f"Public tunnel skipped: {provider} tool not found.", flush=True)
        return None

    pattern = TUNNEL_PROVIDERS[provider]
    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    def _watch_output() -> None:
        assert proc.stdout is not None
        announced = False
        for line in proc.stdout:
            if not announced:
                match = pattern.search(line)
                if match:
                    print(f"Public URL: {match.group(0)}", flush=True)
                    announced = True

    threading.Thread(target=_watch_output, daemon=True).start()
    return proc


def serve(
    host: str = HOST,
    port: int = DEFAULT_PORT,
    enable_tunnel: bool = True,
    tunnel_provider: str = "localhost.run",
) -> None:
    """Start the HTTP server bound to host:port and print access URLs."""
    lan_ip = get_lan_ip()
    public_ip = get_public_ip()

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=WEB_DIR)
    tunnel_proc: subprocess.Popen[str] | None = None

    with ReusableThreadingTCPServer((host, port), handler) as httpd:
        print(f"Bound to:   http://{host}:{port}/", flush=True)
        print(f"Local URL:  http://localhost:{port}/", flush=True)
        print(f"LAN IP:     http://{lan_ip}:{port}/", flush=True)
        print(f"Public IP:  {public_ip or 'unavailable'}", flush=True)

        if enable_tunnel:
            tunnel_proc = start_tunnel(port, tunnel_provider)

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.", flush=True)
        finally:
            if tunnel_proc and tunnel_proc.poll() is None:
                tunnel_proc.terminate()
                try:
                    tunnel_proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    tunnel_proc.kill()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Serve Tic-Tac-Toe on 0.0.0.0.")
    parser.add_argument("port", nargs="?", type=int, default=DEFAULT_PORT, help="Port to listen on (default: 8000)")
    parser.add_argument("--no-tunnel", action="store_true", help="Disable public tunnel")
    parser.add_argument(
        "--tunnel",
        choices=tuple(TUNNEL_PROVIDERS.keys()),
        default="localhost.run",
        help="Tunnel provider (default: localhost.run)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    serve(HOST, args.port, enable_tunnel=not args.no_tunnel, tunnel_provider=args.tunnel)
