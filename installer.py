"""On-demand download & installation of optional engine components.

The Engines popup in the UI can call these to install a missing engine without
requiring administrator rights:

* ``libreoffice`` — downloads the official MSI and extracts it locally with
  ``msiexec /a`` into ``%LOCALAPPDATA%\\LocalFileConverter\\tools\\libreoffice``.
* ``ffmpeg`` — downloads a static FFmpeg build and copies ``ffmpeg.exe`` /
  ``ffprobe.exe`` into ``%LOCALAPPDATA%\\LocalFileConverter\\tools\\ffmpeg\\bin``.

Each install runs in a background thread; progress is exposed through
:func:`state` and polled by the web UI.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile

import paths

_CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0

FFMPEG_URL = ("https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/"
              "ffmpeg-master-latest-win64-gpl.zip")
LO_FALLBACK_VERSION = "26.8.3"

COMPONENTS = {
    "libreoffice": {"engine": "office", "label": "LibreOffice", "size_mb": 360},
    "ffmpeg": {"engine": "media", "label": "FFmpeg", "size_mb": 196},
}

_lock = threading.Lock()
_states: dict[str, dict] = {}
_ACTIVE = ("downloading", "extracting", "finalizing")


def component_for_engine(engine_id: str) -> str | None:
    for cid, meta in COMPONENTS.items():
        if meta["engine"] == engine_id:
            return cid
    return None


def state(component: str) -> dict:
    with _lock:
        st = _states.get(component)
        if not st:
            return {"state": "idle", "progress": 0, "message": ""}
        return dict(st)


def _set(component: str, **kw) -> None:
    with _lock:
        st = _states.setdefault(component, {"state": "idle", "progress": 0, "message": ""})
        st.update(kw)


def start(component: str) -> dict:
    if component not in COMPONENTS:
        raise ValueError(f"unknown component: {component}")
    with _lock:
        st = _states.get(component)
        if st and st.get("state") in _ACTIVE:
            return dict(st)
        _states[component] = {"state": "downloading", "progress": 0, "message": ""}
    threading.Thread(target=_run, args=(component,), daemon=True).start()
    return state(component)


def _run(component: str) -> None:
    try:
        if component == "libreoffice":
            _install_libreoffice()
        elif component == "ffmpeg":
            _install_ffmpeg()
        _set(component, state="done", progress=100, message="")
    except Exception as exc:  # noqa: BLE001
        _set(component, state="error", message=str(exc))
    finally:
        _refresh_engines()


def _refresh_engines() -> None:
    try:
        from converter.engines import media_engine, office_engine
        if hasattr(office_engine, "refresh"):
            office_engine.refresh()
        if hasattr(media_engine, "refresh"):
            media_engine.refresh()
    except Exception:
        pass


# --------------------------------------------------------------------------
# download helpers
# --------------------------------------------------------------------------
def _curl() -> str | None:
    return shutil.which("curl") or shutil.which("curl.exe")


def _content_length(url: str) -> int:
    curl = _curl()
    if not curl:
        return 0
    try:
        out = subprocess.run(
            [curl, "-sIL", "--max-time", "30", url],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=45,
            creationflags=_CREATE_NO_WINDOW,
        ).stdout.decode("utf-8", "ignore")
        lengths = [int(m) for m in re.findall(r"(?i)content-length:\s*(\d+)", out)]
        return max(lengths) if lengths else 0
    except Exception:
        return 0


def _download(url: str, dest: str, component: str, lo: int, hi: int) -> str:
    curl = _curl()
    if not curl:
        raise RuntimeError("curl.exe is required to download components")
    total = _content_length(url)
    if total <= 0:
        # fall back to the approximate size so progress still moves
        total = int(COMPONENTS.get(component, {}).get("size_mb", 0)) * 1024 * 1024
    proc = subprocess.Popen(
        [curl, "-L", "--retry", "5", "--retry-all-errors", "--retry-delay", "2",
         "--connect-timeout", "30", "--fail", "-sS", "-o", dest, url],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        creationflags=_CREATE_NO_WINDOW,
    )
    while proc.poll() is None:
        try:
            size = os.path.getsize(dest)
        except OSError:
            size = 0
        if total > 0:
            pct = min(100, size * 100 // total)
            _set(component, progress=int(lo + (hi - lo) * pct / 100))
        time.sleep(0.4)
    if proc.returncode != 0:
        err = (proc.stderr.read() if proc.stderr else b"").decode("utf-8", "ignore")
        raise RuntimeError(f"download failed (curl exit {proc.returncode}): {err[:200]}")
    if not os.path.exists(dest) or os.path.getsize(dest) == 0:
        raise RuntimeError("download produced an empty file")
    return dest


# --------------------------------------------------------------------------
# LibreOffice
# --------------------------------------------------------------------------
def _latest_libreoffice_version() -> str:
    curl = _curl()
    if curl:
        try:
            out = subprocess.run(
                [curl, "-sL", "--max-time", "30", "https://download.documentfoundation.org/libreoffice/stable/"],
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=45,
                creationflags=_CREATE_NO_WINDOW,
            ).stdout.decode("utf-8", "ignore")
            versions = set(re.findall(r"\b(\d+\.\d+\.\d+)\b", out))
            if versions:
                return max(versions, key=lambda v: tuple(int(x) for x in v.split(".")))
        except Exception:
            pass
    return LO_FALLBACK_VERSION


def _install_libreoffice() -> None:
    comp = "libreoffice"
    tmp = tempfile.mkdtemp(prefix="lfc_lo_")
    try:
        ver = _latest_libreoffice_version()
        url = (f"https://download.documentfoundation.org/libreoffice/stable/{ver}/win/x86_64/"
               f"LibreOffice_{ver}_Win_x86-64.msi")
        msi = os.path.join(tmp, "libreoffice.msi")
        _set(comp, state="downloading", progress=0)
        _download(url, msi, comp, 0, 85)

        _set(comp, state="extracting", progress=86)
        layout = os.path.join(tmp, "layout")
        os.makedirs(layout, exist_ok=True)
        proc = subprocess.run(
            ["msiexec.exe", "/a", msi, "/qn", f"TARGETDIR={layout}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=1800, creationflags=_CREATE_NO_WINDOW,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"msiexec failed with exit code {proc.returncode}")

        _set(comp, state="finalizing", progress=95)
        found = None
        for base, _dirs, files in os.walk(layout):
            if "soffice.exe" in [f.lower() for f in files]:
                found = os.path.join(base, "soffice.exe")
                break
        if not found:
            raise RuntimeError("soffice.exe not found after extraction")
        lo_root = os.path.dirname(os.path.dirname(found))  # ...\LibreOffice
        dest = os.path.join(paths.data_dir(), "tools", "libreoffice")
        if os.path.exists(dest):
            shutil.rmtree(dest, ignore_errors=True)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.move(lo_root, dest)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# --------------------------------------------------------------------------
# FFmpeg
# --------------------------------------------------------------------------
def _install_ffmpeg() -> None:
    comp = "ffmpeg"
    tmp = tempfile.mkdtemp(prefix="lfc_ff_")
    try:
        zpath = os.path.join(tmp, "ffmpeg.zip")
        _set(comp, state="downloading", progress=0)
        _download(FFMPEG_URL, zpath, comp, 0, 80)

        _set(comp, state="extracting", progress=82)
        dest_bin = os.path.join(paths.data_dir(), "tools", "ffmpeg", "bin")
        os.makedirs(dest_bin, exist_ok=True)
        with zipfile.ZipFile(zpath) as z:
            wanted = [m for m in z.namelist()
                      if m.lower().endswith(("/bin/ffmpeg.exe", "/bin/ffprobe.exe"))]
            if not wanted:
                raise RuntimeError("ffmpeg.exe not found in archive")
            for member in wanted:
                target = os.path.join(dest_bin, os.path.basename(member))
                with z.open(member) as src, open(target, "wb") as out:
                    shutil.copyfileobj(src, out, 1024 * 1024)
        _set(comp, state="finalizing", progress=95)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
