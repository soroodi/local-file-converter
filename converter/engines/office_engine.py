"""Office document engine backed by a local LibreOffice installation.

LibreOffice performs high quality conversions among the Microsoft Office and
OpenDocument families as well as to PDF.  If LibreOffice is not installed the
engine simply reports itself as unavailable.
"""

from __future__ import annotations

import glob
import os
import shutil
import subprocess
import sys
import tempfile

import paths
from .base import BaseEngine, ConversionError

_CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def find_soffice() -> str | None:
    candidates = [shutil.which("soffice"), shutil.which("libreoffice"), shutil.which("soffice.exe")]
    for env in ("ProgramFiles", "ProgramFiles(x86)", "ProgramW6432"):
        base = os.environ.get(env)
        if base:
            candidates.append(os.path.join(base, "LibreOffice", "program", "soffice.exe"))
    local = os.environ.get("LOCALAPPDATA")
    if local:
        candidates.append(os.path.join(local, "Programs", "LibreOffice", "program", "soffice.exe"))
    for tools in paths.tools_dirs():
        candidates.append(os.path.join(tools, "libreoffice", "program", "soffice.exe"))
    for c in candidates:
        if c and os.path.exists(c):
            return c
    patterns = [
        os.path.join(os.environ.get("ProgramFiles", "C:\\Program Files"),
                     "LibreOffice*", "program", "soffice.exe"),
    ]
    for tools in paths.tools_dirs():
        patterns.append(os.path.join(tools, "LibreOffice*", "program", "soffice.exe"))
        patterns.append(os.path.join(tools, "libreoffice*", "program", "soffice.exe"))
    for pat in patterns:
        hits = sorted(glob.glob(pat), reverse=True)
        if hits:
            return hits[0]
    return None


SOFFICE = find_soffice()


def refresh() -> str | None:
    """Re-detect LibreOffice (used after an on-demand install)."""
    global SOFFICE
    SOFFICE = find_soffice()
    return SOFFICE

# format id -> LibreOffice "convert-to" filter spec
_FILTERS = {
    "pdf": "pdf",
    "docx": "docx:MS Word 2007 XML",
    "doc": "doc:MS Word 97",
    "odt": "odt:writer8",
    "rtf": "rtf:Rich Text Format",
    "txt": "txt:Text",
    "html": "html:HTML (StarWriter)",
    "xlsx": "xlsx:Calc MS Excel 2007 XML",
    "xls": "xls:MS Excel 97",
    "ods": "ods:calc8",
    "csv": "csv:Text - txt - csv (StarCalc)",
    "pptx": "pptx:Impress MS PowerPoint 2007 XML",
    "ppt": "ppt:MS PowerPoint 97",
    "odp": "odp:impress8",
    "epub": "epub:EPUB",
    "png": "png",
    "jpg": "jpg",
}


class OfficeEngine(BaseEngine):
    id = "office"
    label = "LibreOffice"
    priority = 80

    def is_available(self) -> bool:
        if not SOFFICE:
            refresh()
        return bool(SOFFICE)

    def reason_unavailable(self) -> str:
        return "LibreOffice not found"

    def input_formats(self) -> set[str]:
        return {"doc", "docx", "odt", "rtf", "txt", "html", "xls", "xlsx",
                "ods", "csv", "ppt", "pptx", "odp", "epub"}

    def output_formats(self) -> set[str]:
        return {"pdf", "docx", "doc", "odt", "rtf", "txt", "html", "xlsx",
                "xls", "ods", "csv", "pptx", "ppt", "odp", "epub"}

    def targets_for(self, fmt: str) -> set[str]:
        if fmt in self.input_formats():
            return self.output_formats() - {fmt}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if not SOFFICE:
            refresh()
        if not SOFFICE:
            raise ConversionError("LibreOffice is not available")
        spec = _FILTERS.get(dst_fmt)
        if not spec:
            raise ConversionError(f"LibreOffice cannot write {dst_fmt}")
        out_ext = spec.split(":", 1)[0]

        tmpdir = tempfile.mkdtemp(prefix="conv_lo_")
        try:
            # LibreOffice keys off the source extension, so normalise it.
            src_copy = os.path.join(tmpdir, f"input.{src_fmt}")
            shutil.copyfile(src_path, src_copy)
            out_dir = os.path.join(tmpdir, "out")
            os.makedirs(out_dir, exist_ok=True)
            # a private user profile per run avoids "another instance is
            # running" errors when several conversions happen at once
            profile = os.path.join(tmpdir, "lo_profile")
            os.makedirs(profile, exist_ok=True)
            profile_url = "file:///" + profile.replace(os.sep, "/").lstrip("/")

            cmd = [
                SOFFICE, "--headless", "--norestore", "--nolockcheck",
                "--nodefault", "--nologo", "--nofirststartwizard",
                f"-env:UserInstallation={profile_url}",
                "--convert-to", spec, "--outdir", out_dir, src_copy,
            ]
            proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                  timeout=600, creationflags=_CREATE_NO_WINDOW)
            produced = glob.glob(os.path.join(out_dir, f"*.{out_ext}"))
            if not produced:
                err = (proc.stderr or b"").decode("utf-8", "ignore").strip()
                raise ConversionError(f"LibreOffice failed: {err[:300] or 'no output'}")
            shutil.move(produced[0], out_path)
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
