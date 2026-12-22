"""Archive engine: convert between ZIP / TAR / TAR.GZ / TAR.BZ2 / TAR.XZ /
GZIP / BZIP2 / XZ / LZMA / 7z by extracting and re-packing."""

from __future__ import annotations

import bz2
import gzip
import lzma
import os
import shutil
import tarfile
import tempfile
import zipfile

from .base import BaseEngine, ConversionError

try:
    import py7zr  # type: ignore
except Exception:
    py7zr = None

TAR_FAMILY = {"tar", "tgz", "tbz2", "txz"}
SINGLE = {"gz", "bz2", "xz", "lzma"}
ARCHIVES = {"zip", "7z"} | TAR_FAMILY | SINGLE

# any file can be wrapped into one of these
UNIVERSAL = {"zip", "gz", "bz2", "xz"}


class ArchiveEngine(BaseEngine):
    id = "archive"
    label = "Archives"
    priority = 50

    def is_available(self) -> bool:
        return True

    def input_formats(self) -> set[str]:
        fmts = set(ARCHIVES)
        if py7zr is None:
            fmts.discard("7z")
        return fmts

    def output_formats(self) -> set[str]:
        fmts = set(ARCHIVES)
        if py7zr is None:
            fmts.discard("7z")
        return fmts

    def targets_for(self, fmt: str) -> set[str]:
        if fmt in self.input_formats():
            return self.output_formats() - {fmt}
        if fmt in self.output_formats():
            return set()
        # allow compressing any file into a simple archive
        return {t for t in UNIVERSAL if t != fmt}

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if src_fmt not in self.input_formats():
            # wrap a single arbitrary file into an archive/compressed container
            tmpdir = tempfile.mkdtemp(prefix="conv_pack_")
            try:
                name = os.path.basename(src_path) or "file.bin"
                entry = os.path.join(tmpdir, name)
                shutil.copyfile(src_path, entry)
                _pack(dst_fmt, tmpdir, out_path)
            finally:
                shutil.rmtree(tmpdir, ignore_errors=True)
            return
        workdir = tempfile.mkdtemp(prefix="conv_arc_")
        try:
            _extract(src_path, src_fmt, workdir)
            entries = _listdir(workdir)
            if dst_fmt in SINGLE and len(entries) != 1:
                raise ConversionError(
                    f"{dst_fmt.upper()} can only hold a single file, "
                    f"but the archive contains {len(entries)} entries")
            _pack(dst_fmt, workdir, out_path)
        finally:
            shutil.rmtree(workdir, ignore_errors=True)


def _listdir(root: str) -> list[str]:
    out = []
    for base, _dirs, files in os.walk(root):
        for f in files:
            out.append(os.path.join(base, f))
    return out


def _extract(path: str, fmt: str, dest: str) -> None:
    if fmt == "zip":
        with zipfile.ZipFile(path) as z:
            _safe_extract_zip(z, dest)
    elif fmt in TAR_FAMILY or fmt == "tar":
        with tarfile.open(path, "r:*") as t:
            _safe_extract_tar(t, dest)
    elif fmt == "7z":
        if py7zr is None:
            raise ConversionError("py7zr is not installed")
        with py7zr.SevenZipFile(path, "r") as z:
            z.extractall(dest)
    elif fmt == "gz":
        _extract_single(gzip.open(path, "rb"), path, dest)
    elif fmt == "bz2":
        _extract_single(bz2.open(path, "rb"), path, dest)
    elif fmt in ("xz", "lzma"):
        _extract_single(lzma.open(path, "rb"), path, dest)
    else:
        raise ConversionError(f"Cannot extract {fmt}")


def _extract_single(stream, path: str, dest: str) -> None:
    name = os.path.basename(path)
    for suffix in (".gz", ".gzip", ".bz2", ".xz", ".lzma", ".tgz", ".tbz2", ".txz"):
        if name.lower().endswith(suffix):
            name = name[: -len(suffix)]
            break
    else:
        name = name + ".out"
    if not name:
        name = "output"
    with stream as fh, open(os.path.join(dest, name), "wb") as out:
        shutil.copyfileobj(fh, out)


def _safe_extract_zip(z: zipfile.ZipFile, dest: str) -> None:
    base = os.path.abspath(dest)
    for member in z.namelist():
        target = os.path.abspath(os.path.join(dest, member))
        if not target.startswith(base):
            raise ConversionError("Unsafe path in archive")
    z.extractall(dest)


def _safe_extract_tar(t: tarfile.TarFile, dest: str) -> None:
    base = os.path.abspath(dest)
    for member in t.getmembers():
        target = os.path.abspath(os.path.join(dest, member.name))
        if not target.startswith(base):
            raise ConversionError("Unsafe path in archive")
        if member.issym() or member.islnk():
            raise ConversionError("Links are not allowed in archives")
    t.extractall(dest)


def _pack(fmt: str, src_dir: str, out_path: str) -> None:
    entries = _listdir(src_dir)
    if fmt == "zip":
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
            for f in entries:
                z.write(f, os.path.relpath(f, src_dir))
    elif fmt in ("tar", "tgz", "tbz2", "txz"):
        mode = {"tar": "w", "tgz": "w:gz", "tbz2": "w:bz2", "txz": "w:xz"}[fmt]
        with tarfile.open(out_path, mode) as t:
            for f in entries:
                t.add(f, arcname=os.path.relpath(f, src_dir))
    elif fmt == "7z":
        if py7zr is None:
            raise ConversionError("py7zr is not installed")
        with py7zr.SevenZipFile(out_path, "w") as z:
            for f in entries:
                z.write(f, os.path.relpath(f, src_dir))
    elif fmt in SINGLE:
        if len(entries) != 1:
            raise ConversionError(f"{fmt.upper()} needs exactly one file")
        with open(entries[0], "rb") as fh:
            data = fh.read()
        if fmt == "gz":
            with gzip.open(out_path, "wb") as out:
                out.write(data)
        elif fmt == "bz2":
            with bz2.open(out_path, "wb") as out:
                out.write(data)
        elif fmt == "xz":
            with lzma.open(out_path, "wb", format=lzma.FORMAT_XZ) as out:
                out.write(data)
        elif fmt == "lzma":
            with lzma.open(out_path, "wb", format=lzma.FORMAT_ALONE) as out:
                out.write(data)
    else:
        raise ConversionError(f"Cannot create {fmt}")
