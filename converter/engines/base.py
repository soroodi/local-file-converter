"""Base class and helpers shared by all conversion engines."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys


class ConversionError(Exception):
    """Raised when a conversion cannot be performed."""


# Hide console windows spawned by child processes on Windows.
_CREATE_NO_WINDOW = 0x08000000 if sys.platform == "win32" else 0


def run(cmd, timeout: int = 1800, cwd: str | None = None) -> subprocess.CompletedProcess:
    """Run a subprocess, capturing output, never showing a console window."""
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.DEVNULL,
            timeout=timeout,
            cwd=cwd,
            creationflags=_CREATE_NO_WINDOW,
        )
    except FileNotFoundError as exc:
        raise ConversionError(f"Executable not found: {cmd[0]}") from exc
    except subprocess.TimeoutExpired as exc:
        raise ConversionError("Conversion timed out") from exc
    return proc


def which(name: str) -> str | None:
    return shutil.which(name)


class BaseEngine:
    """A conversion engine.

    Subclasses declare the formats they can read/write and implement
    :meth:`convert`.  The default :meth:`targets_for` allows any readable
    source to be converted to any writable target.
    """

    id = "base"
    label = "Base"
    priority = 100

    # -- capability ------------------------------------------------------
    def is_available(self) -> bool:
        return False

    def reason_unavailable(self) -> str:
        return "engine not available"

    def input_formats(self) -> set[str]:
        return set()

    def output_formats(self) -> set[str]:
        return set()

    def targets_for(self, fmt: str) -> set[str]:
        if fmt in self.input_formats():
            return set(self.output_formats()) - {fmt}
        return set()

    def supports(self, src_fmt: str, dst_fmt: str) -> bool:
        return dst_fmt in self.targets_for(src_fmt)

    # -- execution -------------------------------------------------------
    def convert(self, src_path: str, src_fmt: str, dst_fmt: str,
                options: dict, out_path: str) -> None:
        raise NotImplementedError

    # -- helper ----------------------------------------------------------
    @staticmethod
    def ensure_parent(path: str) -> None:
        d = os.path.dirname(os.path.abspath(path))
        os.makedirs(d, exist_ok=True)
