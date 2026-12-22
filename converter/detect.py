"""File type detection using magic bytes, container inspection and
extension fallbacks.  Pure standard library so it always works offline."""

from __future__ import annotations

import os
import zipfile

from . import formats as F

# --------------------------------------------------------------------------
# Magic byte signatures:  (offset, bytes) -> format id
# --------------------------------------------------------------------------
_MAGIC = [
    (0, b"%PDF", "pdf"),
    (0, b"\x89PNG\r\n\x1a\n", "png"),
    (0, b"\xff\xd8\xff", "jpg"),
    (0, b"GIF87a", "gif"),
    (0, b"GIF89a", "gif"),
    (0, b"BM", "bmp"),
    (0, b"II*\x00", "tiff"),
    (0, b"MM\x00*", "tiff"),
    (0, b"8BPS", "psd"),
    (0, b"DDS ", "dds"),
    (0, b"qoif", "qoi"),
    (0, b"\x76\x2f\x31\x01", "exr"),
    (0, b"#?RADIANCE", "hdr"),
    (0, b"#?RGBE", "hdr"),
    (0, b"SIMPLE  =", "fits"),
    (0, b"\x00\x00\x01\x00", "ico"),
    (0, b"AT&TFORM", "djvu"),
    # audio / video
    (0, b"fLaC", "flac"),
    (0, b"OggS", "ogg"),
    (0, b"ID3", "mp3"),
    (0, b"\xff\xfb", "mp3"), (0, b"\xff\xf3", "mp3"),
    (0, b"\xff\xf2", "mp3"), (0, b"\xff\xfa", "mp3"),
    (0, b"FLV", "flv"),
    (0, b"\x1a\x45\xdf\xa3", "mkv"),
    (0, b"\x30\x26\xb2\x75", "asf"),
    (0, b".snd", "au"),
    # documents
    (0, b"{\\rtf", "rtf"),
    (0, b"%!PS", "eps"),
    (0, b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1", "doc"),  # OLE2 (doc/xls/ppt)
    # archives / compression
    (0, b"\x1f\x8b", "gz"),
    (0, b"BZh", "bz2"),
    (0, b"\xfd7zXZ\x00", "xz"),
    (0, b"7z\xbc\xaf\x27\x1c", "7z"),
    (0, b"Rar!\x1a\x07", "rar"),
    (0, b"\x28\xb5\x2f\xfd", "zst"),
    (0, b"\x04\x22\x4d\x18", "lz4"),
    (0, b"MSCF", "cab"),
    # fonts
    (0, b"\x00\x01\x00\x00\x00", "ttf"),
    (0, b"true", "ttf"),
    (0, b"OTTO", "otf"),
    (0, b"wOFF", "woff"),
    (0, b"wOF2", "woff2"),
    (0, b"\x4c\x50", "eot"),
]

_TEXT_PREFIXES = [
    (b"<!doctype html", "html"),
    (b"<html", "html"),
    (b"<?xml", None),          # resolved further
    (b"<svg", "svg"),
    (b"{\\rtf", "rtf"),
    (b"%!ps", "eps"),
    (b"{\"", "json"),
    (b"[{", "json"),
    (b"{\n", "json"),
]

_MIME_TO_FMT = {
    "application/epub+zip": "epub",
    "application/vnd.oasis.opendocument.text": "odt",
    "application/vnd.oasis.opendocument.spreadsheet": "ods",
    "application/vnd.oasis.opendocument.presentation": "odp",
    "application/vnd.oasis.opendocument.graphics": "odg",
}


def _ext_candidates(filename: str | None) -> list[str]:
    if not filename:
        return []
    base = os.path.basename(filename).lower()
    parts = base.split(".")
    out = []
    if len(parts) >= 2:
        out.append(parts[-1])
    if len(parts) >= 3:
        out.append(parts[-2] + "." + parts[-1])
    return [p for p in out if p]


def _inspect_zip(path: str) -> str | None:
    try:
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
            lownames = [n.lower() for n in names]
            try:
                if "mimetype" in names:
                    mt = z.read("mimetype").decode("ascii", "ignore").strip()
                    if mt in _MIME_TO_FMT:
                        return _MIME_TO_FMT[mt]
            except Exception:
                pass
            joined = "\n".join(lownames)
            if "word/document.xml" in joined:
                return "docx"
            if "xl/workbook.xml" in joined or "xl/sharedstrings.xml" in joined:
                return "xlsx"
            if "ppt/presentation.xml" in joined:
                return "pptx"
            if "meta-inf/manifest.xml" in joined and "mimetype" in names:
                return "epub"
            return "zip"
    except Exception:
        return None


def _sniff_text(head: bytes) -> str | None:
    sample = head[:4096]
    low = sample.lstrip().lower()
    for prefix, fmt in _TEXT_PREFIXES:
        if low.startswith(prefix):
            if fmt is not None:
                return fmt
            # XML-ish: check for signature / svg / rss / epub-ish containers
            body = low[:600]
            if b"<svg" in body:
                return "svg"
            if b"<html" in body or b"<!doctype html" in body:
                return "html"
            if b"<fictionbook" in body:
                return "fb2"
            return "xml"
    # crude structural sniff for json
    stripped = sample.lstrip()
    if stripped[:1] in (b"{", b"["):
        try:
            import json
            json.loads(sample.decode("utf-8", "ignore"))
            return "json"
        except Exception:
            pass
    return None


def detect(path: str, filename: str | None = None) -> dict:
    """Detect the format of a file on disk.

    Returns a dict with: id, name, ext, mime, cat, confidence, size, filename.
    """
    filename = filename or os.path.basename(path)
    size = os.path.getsize(path) if os.path.exists(path) else 0

    with open(path, "rb") as fh:
        head = fh.read(600)

    fmt = None
    confidence = "low"

    # 1) magic bytes
    for offset, sig, candidate in _MAGIC:
        if head[offset:offset + len(sig)] == sig:
            fmt = candidate
            confidence = "high"
            break

    # RIFF based containers
    if head[:4] == b"RIFF":
        kind = head[8:12]
        if kind == b"WEBP":
            fmt, confidence = "webp", "high"
        elif kind == b"WAVE":
            fmt, confidence = "wav", "high"
        elif kind == b"AVI ":
            fmt, confidence = "avi", "high"
        elif kind == b"ACON":
            fmt, confidence = "ani", "high"

    # ISO / MP4 / MOV / M4A
    if head[4:8] == b"ftyp":
        brand = head[8:12]
        fmt, confidence = "mp4", "high"
        if brand in (b"M4A ", b"M4B ", b"mp42", b"isom"):
            if brand in (b"M4A ", b"M4B "):
                fmt = "m4a"
        if brand in (b"qt  ",):
            fmt, confidence = "mov", "high"
    if head[257:262] == b"ustar":
        fmt, confidence = "tar", "high"
    if head[0x8001:0x8006] == b"CD001":
        fmt, confidence = "iso", "high"
    if head[128:132] == b"DICM":
        fmt, confidence = "dcm", "high"
    # MPEG-TS sync
    if head[0:1] == b"\x47" and head[188:189] == b"\x47":
        fmt, confidence = "ts", "medium"
    # AVI/RIFF audio (AIFF is big-endian FORM)
    if head[:4] == b"FORM" and head[8:12] in (b"AIFF", b"AIFC"):
        fmt, confidence = "aiff", "high"

    # zip based containers
    if head[:4] in (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"):
        zfmt = _inspect_zip(path)
        if zfmt:
            fmt, confidence = zfmt, "high"

    # 2) OLE2 office family: refine by extension
    if head[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        ext = (_ext_candidates(filename) or [""])[0]
        fmt = {"xls": "xls", "ppt": "ppt", "doc": "doc"}.get(ext, "doc")
        confidence = "medium"

    # 3) text sniffing
    if fmt is None:
        t = _sniff_text(head)
        if t:
            fmt, confidence = t, "medium"

    # 4) extension fallback
    if fmt is None:
        for cand in _ext_candidates(filename):
            cid = F.canonical(cand)
            if cid:
                fmt, confidence = cid, "low"
                break

    if fmt is None:
        fmt, confidence = "bin", "low"

    meta = F.get(fmt) or {"id": "bin", "name": "Binary Data", "ext": "bin",
                          "mime": "application/octet-stream", "cat": F.OTHER}

    return {
        "id": meta["id"],
        "name": meta["name"],
        "ext": meta["ext"],
        "mime": meta["mime"],
        "cat": meta["cat"],
        "confidence": confidence,
        "size": size,
        "filename": filename,
    }
