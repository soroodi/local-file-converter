"""Path helpers that work both from source and from a frozen (PyInstaller) build."""

from __future__ import annotations

import os
import sys

APP_NAME = "LocalFileConverter"
FROZEN = bool(getattr(sys, "frozen", False))


def _script_dir() -> str:
    return os.path.dirname(os.path.abspath(__file__))


def resource_root() -> str:
    """Directory holding bundled read-only resources (web/, ...)."""
    if FROZEN:
        return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(sys.executable)))
    return _script_dir()


def app_dir() -> str:
    """Directory holding the executable (or the project root in source mode)."""
    if FROZEN:
        return os.path.dirname(os.path.abspath(sys.executable))
    return _script_dir()


def data_dir() -> str:
    """Per-user writable data directory."""
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or os.path.expanduser("~")
    d = os.path.join(base, APP_NAME)
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        pass
    return d


def work_dir() -> str:
    d = os.path.join(data_dir(), "work")
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        pass
    return d


def web_dir() -> str:
    return os.path.join(resource_root(), "web")


def tools_dirs() -> list[str]:
    """Candidate directories that may contain bundled tools (ffmpeg, libreoffice)."""
    candidates = [
        os.path.join(app_dir(), "tools"),
        os.path.join(app_dir(), "_internal", "tools"),
        os.path.join(os.path.dirname(app_dir()), "tools"),
        os.path.join(resource_root(), "tools"),
        os.path.join(data_dir(), "tools"),
    ]
    seen: set[str] = set()
    out: list[str] = []
    for c in candidates:
        n = os.path.normcase(os.path.abspath(c))
        if n not in seen:
            seen.add(n)
            out.append(c)
    return out


def log_path() -> str:
    return os.path.join(data_dir(), "app.log")
