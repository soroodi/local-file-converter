"""Entry point for the local file converter.

Run with:  python app.py            (opens the web UI in your browser)
Options:   --port 8765  --host 127.0.0.1  --no-browser
"""

from __future__ import annotations

import argparse
import os
import socket
import sys
import threading
import time
import webbrowser

from server import serve


def find_free_port(host: str, start: int, tries: int = 20) -> int:
    for offset in range(tries):
        port = start + offset
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind((host, port))
                return port
            except OSError:
                continue
    return start


def open_browser_later(url: str, delay: float = 1.0) -> None:
    def _open():
        time.sleep(delay)
        try:
            webbrowser.open(url)
        except Exception:
            pass
    threading.Thread(target=_open, daemon=True).start()


def main() -> int:
    parser = argparse.ArgumentParser(description="Local file converter")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()

    port = find_free_port(args.host, args.port)
    url = f"http://{args.host}:{port}/"
    httpd = serve(args.host, port)

    print("=" * 58)
    print("  Local File Converter  -  مبدل فایل محلی")
    print("=" * 58)
    print(f"  Server running at:  {url}")
    print("  Press Ctrl+C to stop.")
    print("=" * 58)

    if not args.no_browser:
        open_browser_later(url)

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
