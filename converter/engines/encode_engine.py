"""Encoding engine: Base64 / Hexadecimal <-> binary or text."""

from __future__ import annotations

import base64
import binascii

from .base import BaseEngine, ConversionError


class EncodeEngine(BaseEngine):
    id = "encode"
    label = "Base64 / Hex"
    priority = 30

    def is_available(self) -> bool:
        return True

    def input_formats(self) -> set[str]:
        return {"base64", "hex", "bin"}

    def output_formats(self) -> set[str]:
        return {"base64", "hex", "bin", "txt"}

    def targets_for(self, fmt: str) -> set[str]:
        if fmt in self.input_formats():
            return self.output_formats() - {fmt}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if src_fmt == "base64":
            raw = _read_bytes(src_path)
            try:
                data = base64.b64decode(raw, validate=False)
            except (binascii.Error, ValueError) as exc:
                raise ConversionError(f"Invalid Base64 input: {exc}") from exc
        elif src_fmt == "hex":
            raw = _read_bytes(src_path).decode("ascii", "ignore")
            clean = "".join(raw.split()).replace("0x", "")
            try:
                data = bytes.fromhex(clean)
            except ValueError as exc:
                raise ConversionError(f"Invalid hex input: {exc}") from exc
        else:  # binary
            data = _read_bytes(src_path)

        if dst_fmt == "base64":
            with open(out_path, "wb") as fh:
                fh.write(base64.b64encode(data))
        elif dst_fmt == "hex":
            with open(out_path, "wb") as fh:
                fh.write(data.hex().encode("ascii"))
        elif dst_fmt in ("bin", "txt"):
            with open(out_path, "wb") as fh:
                fh.write(data)
        else:
            raise ConversionError(f"Unsupported target {dst_fmt}")


def _read_bytes(path: str) -> bytes:
    with open(path, "rb") as fh:
        return fh.read()
