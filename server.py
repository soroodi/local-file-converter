"""Local HTTP server (standard library only) exposing the conversion API and
serving the single-page web UI."""

from __future__ import annotations

import json
import mimetypes
import os
import shutil
import tempfile
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from converter import formats as F
from converter.detect import detect
from converter.engines.base import ConversionError
from converter.registry import Registry

import installer
import paths

WEB_DIR = paths.web_dir()
WORK_DIR = paths.work_dir()
MAX_UPLOAD = 4 * 1024 * 1024 * 1024  # 4 GB

MIME_OVERRIDES = {
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".woff2": "font/woff2",
    ".woff": "font/woff",
}

_registry: Registry | None = None


def registry() -> Registry:
    global _registry
    if _registry is None:
        _registry = Registry()
    return _registry


def engines_payload() -> list[dict]:
    """Engine status enriched with on-demand install state."""
    engines = registry().engine_status()
    for e in engines:
        comp = installer.component_for_engine(e["id"])
        if comp:
            meta = installer.COMPONENTS[comp]
            st = installer.state(comp)
            e["install"] = {
                "component": comp,
                "label": meta["label"],
                "size_mb": meta["size_mb"],
                "state": st.get("state", "idle"),
                "progress": st.get("progress", 0),
                "message": st.get("message", ""),
            }
    return engines


class Handler(BaseHTTPRequestHandler):
    server_version = "LocalConverter/1.0"
    protocol_version = "HTTP/1.1"

    # -- logging ---------------------------------------------------------
    def log_message(self, fmt, *args):  # keep the console tidy
        return

    # -- helpers ---------------------------------------------------------
    def _send_json(self, obj, status=200, close=False):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if close:
            self.send_header("Connection", "close")
            self.close_connection = True
        self.end_headers()
        self.wfile.write(data)

    def _send_text(self, text, status=200, ctype="text/plain; charset=utf-8"):
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_file_download(self, path, download_name, ctype):
        try:
            size = os.path.getsize(path)
        except OSError:
            return self._send_json({"error": "Output file missing"}, 500)
        ascii_name = download_name.encode("ascii", "ignore").decode("ascii") or "download"
        from urllib.parse import quote
        disposition = (f'attachment; filename="{ascii_name}"; '
                       f"filename*=UTF-8''{quote(download_name)}")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", disposition)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            with open(path, "rb") as fh:
                shutil.copyfileobj(fh, self.wfile, 1024 * 1024)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _read_body_to_file(self, dest):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0:
            raise ConversionError("Empty request body")
        if length > MAX_UPLOAD:
            raise ConversionError("File is too large")
        remaining = length
        total = 0
        with open(dest, "wb") as fh:
            while remaining > 0:
                chunk = self.rfile.read(min(1024 * 1024, remaining))
                if not chunk:
                    break
                fh.write(chunk)
                remaining -= len(chunk)
                total += len(chunk)
        return total

    # -- routing ---------------------------------------------------------
    def do_GET(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        try:
            if path == "/api/formats":
                return self._api_formats()
            if path == "/api/engines":
                return self._send_json({"engines": engines_payload()})
            if path == "/api/install/status":
                return self._api_install_status(parse_qs(parsed.query))
            if path == "/api/health":
                return self._send_json({"status": "ok"})
            if path.startswith("/api/"):
                return self._send_json({"error": "Unknown endpoint"}, 404)
            return self._serve_static(path)
        except Exception:
            traceback.print_exc()
            return self._send_json({"error": "Internal server error"}, 500)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Allow", "GET, POST, OPTIONS")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        query = parse_qs(parsed.query)
        try:
            if path == "/api/detect":
                return self._api_detect(query)
            if path == "/api/convert":
                return self._api_convert(query)
            if path == "/api/install":
                return self._api_install(query)
            return self._send_json({"error": "Unknown endpoint"}, 404, close=True)
        except ConversionError as exc:
            return self._send_json({"error": str(exc)}, 422, close=True)
        except Exception:
            traceback.print_exc()
            return self._send_json({"error": "Internal server error"}, 500, close=True)

    # -- api -------------------------------------------------------------
    def _api_install(self, query):
        comp = _first(query, "component", "")
        if comp not in installer.COMPONENTS:
            return self._send_json({"error": f"Unknown component: {comp}"}, 400)
        try:
            st = installer.start(comp)
        except Exception as exc:  # noqa: BLE001
            return self._send_json({"error": str(exc)}, 500)
        return self._send_json({"install": st})

    def _api_install_status(self, query):
        comp = _first(query, "component", "")
        if comp not in installer.COMPONENTS:
            return self._send_json({"error": f"Unknown component: {comp}"}, 400)
        return self._send_json({"install": installer.state(comp)})

    def _api_formats(self):
        formats = []
        for cid in F.all_ids():
            meta = F.get(cid)
            formats.append({k: meta[k] for k in ("id", "name", "cat", "ext", "mime")})
        return self._send_json({
            "formats": formats,
            "categories": F.CATEGORY_LABELS,
            "engines": engines_payload(),
        })

    def _api_detect(self, query):
        filename = _first(query, "filename", "upload.bin")
        os.makedirs(WORK_DIR, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=WORK_DIR, prefix="in_", suffix=".tmp")
        os.close(fd)
        try:
            self._read_body_to_file(tmp)
            info = detect(tmp, filename)
            targets = registry().targets_detailed(info["id"])
            info["filename"] = filename
            return self._send_json({
                "file": info,
                "targets": targets,
                "target_count": len(targets),
            })
        finally:
            _rm(tmp)

    def _api_convert(self, query):
        filename = _first(query, "filename", "input.bin")
        target = _first(query, "target", "")
        options_raw = _first(query, "options", "{}")
        try:
            options = json.loads(options_raw) if options_raw else {}
        except json.JSONDecodeError:
            options = {}

        target = F.canonical(target) or target
        if not F.exists(target):
            return self._send_json({"error": f"Unknown target format: {target}"}, 400, close=True)

        os.makedirs(WORK_DIR, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=WORK_DIR, prefix="in_", suffix=".tmp")
        os.close(fd)
        out_ext = F.ext_of(target)
        fd2, out_tmp = tempfile.mkstemp(dir=WORK_DIR, prefix="out_", suffix="." + out_ext)
        os.close(fd2)
        try:
            self._read_body_to_file(tmp)
            info = detect(tmp, filename)
            src_fmt = info["id"]

            engine = registry().find_engine(src_fmt, target)
            if engine is None:
                return self._send_json(
                    {"error": f"No engine can convert {src_fmt} to {target}"}, 400)

            try:
                engine.convert(tmp, src_fmt, target, options, out_tmp)
            except ConversionError as exc:
                return self._send_json({"error": str(exc), "engine": engine.id}, 422)
            except Exception as exc:  # noqa: BLE001
                traceback.print_exc()
                return self._send_json({"error": f"Conversion failed: {exc}",
                                        "engine": engine.id}, 500)

            # announce the real (possibly different) container produced
            out_info = detect(out_tmp, f"output.{out_ext}")
            real_ext = out_info["ext"]
            mime = out_info["mime"]
            stem = os.path.splitext(os.path.basename(filename))[0] or "output"
            download_name = f"{stem}.{real_ext}"
            self._send_file_download(out_tmp, download_name, mime)
        finally:
            _rm(tmp)
            _rm(out_tmp)

    # -- static ----------------------------------------------------------
    def _serve_static(self, path):
        if path in ("/", ""):
            path = "/index.html"
        rel = path.lstrip("/")
        full = os.path.abspath(os.path.join(WEB_DIR, rel))
        if not full.startswith(os.path.abspath(WEB_DIR)) or not os.path.isfile(full):
            return self._send_text("Not found", 404)
        ext = os.path.splitext(full)[1].lower()
        ctype = MIME_OVERRIDES.get(ext) or mimetypes.guess_type(full)[0] or "application/octet-stream"
        with open(full, "rb") as fh:
            data = fh.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)


def _first(query, key, default=""):
    vals = query.get(key)
    return vals[0] if vals else default


def _rm(path):
    try:
        os.remove(path)
    except OSError:
        pass


def serve(host="127.0.0.1", port=8765):
    httpd = ThreadingHTTPServer((host, port), Handler)
    return httpd
