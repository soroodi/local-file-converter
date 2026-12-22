"""Entry point for the local file converter.

Source mode:   python app.py            (opens the web UI in your browser)
Options:       --port 8765  --host 127.0.0.1  --no-browser  --desktop

Frozen build:  LocalFileConverter.exe   (opens a native app window; the local
                                         server runs in the background)
"""

from __future__ import annotations

import argparse
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import traceback
import webbrowser

import paths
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


def find_edge() -> str | None:
    exe = "msedge.exe"
    candidates = [
        shutil.which("msedge"),
        os.path.join(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"),
                     "Microsoft", "Edge", "Application", exe),
        os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"),
                     "Microsoft", "Edge", "Application", exe),
        os.path.join(os.environ.get("LOCALAPPDATA", ""),
                     "Microsoft", "Edge", "Application", exe),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return None


def open_browser_later(url: str, delay: float = 1.0) -> None:
    def _open():
        time.sleep(delay)
        try:
            webbrowser.open(url)
        except Exception:
            pass
    threading.Thread(target=_open, daemon=True).start()


def open_app_window(url: str):
    """Open the UI in a chromeless app window using Edge's app mode.

    Returns the Popen handle (so we can keep serving until the window closes),
    or None if we fell back to the default browser.
    """
    edge = find_edge()
    if edge:
        profile = os.path.join(paths.data_dir(), "window-profile")
        try:
            os.makedirs(profile, exist_ok=True)
            cmd = [
                edge,
                f"--app={url}",
                "--window-size=1180,860",
                f"--user-data-dir={profile}",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-background-mode",
            ]
            return subprocess.Popen(cmd)
        except Exception:
            pass
    try:
        webbrowser.open(url)
    except Exception:
        pass
    return None


def _write_log(text: str) -> None:
    try:
        with open(paths.log_path(), "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    except OSError:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Local file converter")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true", help="run the server only")
    parser.add_argument("--desktop", action="store_true", help="open the native app window")
    parser.add_argument("--web", action="store_true", help="open the UI in the default browser (web mode)")
    args = parser.parse_args()

    port = find_free_port(args.host, args.port)
    url = f"http://{args.host}:{port}/"
    httpd = serve(args.host, port)

    desktop = (args.desktop or paths.FROZEN) and not args.no_browser and not args.web

    print("=" * 58)
    print("  Local File Converter  -  مبدل فایل محلی")
    print("=" * 58)
    print(f"  Server running at:  {url}")
    print("  Press Ctrl+C to stop.")
    print("=" * 58)

    if desktop:
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        proc = open_app_window(url)
        if proc is not None:
            try:
                proc.wait()
            except KeyboardInterrupt:
                pass
            try:
                httpd.shutdown()
            except Exception:
                pass
            httpd.server_close()
            return 0
        # fallback: the default browser was opened; keep serving until killed
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            try:
                httpd.shutdown()
            except Exception:
                pass
            httpd.server_close()
        return 0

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
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        _write_log(traceback.format_exc())
        raise
