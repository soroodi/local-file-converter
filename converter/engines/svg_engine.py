"""SVG vector engine: render SVG to PNG / JPEG or convert to PDF using
svglib + reportlab (no native Cairo dependency)."""

from __future__ import annotations

from .base import BaseEngine, ConversionError

try:
    from svglib.svglib import svg2rlg  # type: ignore
    from reportlab.graphics import renderPDF, renderPM  # type: ignore
    _HAVE_SVGLIB = True
except Exception:
    _HAVE_SVGLIB = False


class SvgEngine(BaseEngine):
    id = "svg"
    label = "SVG (svglib)"
    priority = 35

    def is_available(self) -> bool:
        return _HAVE_SVGLIB

    def reason_unavailable(self) -> str:
        return "svglib is not installed"

    def input_formats(self) -> set[str]:
        return {"svg"}

    def output_formats(self) -> set[str]:
        return {"pdf", "png", "jpg"}

    def targets_for(self, fmt: str) -> set[str]:
        if fmt == "svg":
            return {"pdf", "png", "jpg"}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if not _HAVE_SVGLIB:
            raise ConversionError("svglib is not installed")
        try:
            drawing = svg2rlg(src_path)
        except Exception as exc:
            raise ConversionError(f"Cannot read SVG: {exc}") from exc
        if drawing is None:
            raise ConversionError("Empty or unsupported SVG")

        scale = options.get("scale")
        if scale:
            try:
                s = float(scale)
                drawing.scale(s, s)
                drawing.width *= s
                drawing.height *= s
            except (TypeError, ValueError):
                pass

        if dst_fmt == "pdf":
            renderPDF.drawToFile(drawing, out_path)
        elif dst_fmt in ("png", "jpg"):
            try:
                renderPM.drawToFile(drawing, out_path, fmt=dst_fmt.upper())
            except Exception:
                # reportlab's raster backend may be missing; go via PDF + PyMuPDF
                _raster_via_pdf(drawing, dst_fmt, out_path, options)
        else:
            raise ConversionError(f"Unsupported target {dst_fmt}")


def _raster_via_pdf(drawing, dst_fmt, out_path, options):
    import os
    import tempfile
    try:
        import pymupdf as fitz  # type: ignore
    except Exception:
        try:
            import fitz  # type: ignore
        except Exception as exc:
            raise ConversionError(
                "Rasterizing SVG needs PyMuPDF (pip install pymupdf)") from exc
    from PIL import Image

    fd, tmp = tempfile.mkstemp(suffix=".pdf")
    os.close(fd)
    try:
        renderPDF.drawToFile(drawing, tmp)
        with fitz.open(tmp) as doc:
            pix = doc[0].get_pixmap(dpi=int(options.get("dpi") or 150))
            img = Image.frombytes("RGB" if pix.n < 4 else "RGBA",
                                  (pix.width, pix.height), pix.samples)
            if dst_fmt == "jpg" and img.mode != "RGB":
                img = img.convert("RGB")
            img.save(out_path)
    finally:
        try:
            os.remove(tmp)
        except OSError:
            pass
