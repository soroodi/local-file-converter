"""Font engine: convert between TTF / OTF / WOFF / WOFF2 using fontTools."""

from __future__ import annotations

from .base import BaseEngine, ConversionError

try:
    from fontTools.ttLib import TTFont  # type: ignore
except Exception:
    TTFont = None

try:
    import brotli  # noqa: F401  # required to write WOFF2
    _HAVE_BROTLI = True
except Exception:
    _HAVE_BROTLI = False

FONTS = {"ttf", "otf", "woff", "woff2"}
_FLAVOR = {"woff": "woff", "woff2": "woff2", "ttf": None, "otf": None}


class FontEngine(BaseEngine):
    id = "font"
    label = "Fonts (fontTools)"
    priority = 60

    def is_available(self) -> bool:
        return TTFont is not None

    def reason_unavailable(self) -> str:
        return "fonttools is not installed"

    def input_formats(self) -> set[str]:
        return set(FONTS)

    def output_formats(self) -> set[str]:
        out = set(FONTS)
        if not _HAVE_BROTLI:
            out.discard("woff2")
        return out

    def targets_for(self, fmt: str) -> set[str]:
        if fmt in self.input_formats():
            return self.output_formats() - {fmt}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if TTFont is None:
            raise ConversionError("fonttools is not installed")
        if dst_fmt == "woff2" and not _HAVE_BROTLI:
            raise ConversionError("brotli is required to write WOFF2")
        try:
            font = TTFont(src_path)
            font.flavor = _FLAVOR.get(dst_fmt)
            font.save(out_path)
        except Exception as exc:
            raise ConversionError(f"Font conversion failed: {exc}") from exc
