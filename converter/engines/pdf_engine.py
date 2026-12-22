"""PDF engine: PDF <-> text / HTML / images, and PDF page operations
(extract, rotate, compress).  Uses PyMuPDF, pypdf and reportlab when present."""

from __future__ import annotations

import os
import zipfile

from .. import formats as F
from .base import BaseEngine, ConversionError

try:
    from pypdf import PdfReader, PdfWriter
except Exception:
    try:
        from PyPDF2 import PdfReader, PdfWriter  # type: ignore
    except Exception:
        PdfReader = PdfWriter = None

try:
    import pymupdf as fitz  # type: ignore
except Exception:
    try:
        import fitz  # type: ignore
    except Exception:
        fitz = None

try:
    import reportlab  # noqa: F401
    _HAVE_REPORTLAB = True
except Exception:
    _HAVE_REPORTLAB = False

IMAGE_IDS = {i for i, m in F.FORMATS.items() if m["cat"] == F.IMAGE}
TEXT_IN = {"txt", "html", "md"}


class PdfEngine(BaseEngine):
    id = "pdf"
    label = "PDF"
    priority = 15

    def is_available(self) -> bool:
        return any((PdfReader, fitz, _HAVE_REPORTLAB))

    def reason_unavailable(self) -> str:
        return "install pypdf, pymupdf or reportlab"

    def input_formats(self) -> set[str]:
        return {"pdf"} | IMAGE_IDS | TEXT_IN

    def output_formats(self) -> set[str]:
        return {"pdf", "txt", "html", "png", "jpg", "webp"}

    def targets_for(self, fmt: str) -> set[str]:
        if fmt == "pdf":
            return {"pdf", "txt", "html", "png", "jpg", "webp"}
        if fmt in IMAGE_IDS or fmt in TEXT_IN:
            return {"pdf"}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if dst_fmt == "pdf" and src_fmt == "pdf":
            _pdf_ops(src_path, out_path, options)
        elif dst_fmt == "pdf" and src_fmt in IMAGE_IDS:
            _image_to_pdf(src_path, out_path, options)
        elif dst_fmt == "pdf" and src_fmt in TEXT_IN:
            _text_source_to_pdf(src_path, src_fmt, out_path)
        elif src_fmt == "pdf" and dst_fmt == "txt":
            _pdf_to_txt(src_path, out_path)
        elif src_fmt == "pdf" and dst_fmt == "html":
            _pdf_to_html(src_path, out_path)
        elif src_fmt == "pdf" and dst_fmt in ("png", "jpg", "webp"):
            _pdf_to_images(src_path, dst_fmt, out_path, options)
        else:
            raise ConversionError(f"Unsupported PDF conversion {src_fmt} -> {dst_fmt}")


# --------------------------------------------------------------------------
def _pdf_ops(src_path, out_path, options):
    if PdfReader is None:
        raise ConversionError("pypdf is not installed")
    reader = PdfReader(src_path)
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception as exc:
            raise ConversionError("PDF is password protected") from exc
    writer = PdfWriter()
    indices = _parse_ranges(options.get("pages"), len(reader.pages))
    if not indices:
        raise ConversionError("No pages selected")
    rotate = options.get("rotate")
    for i in indices:
        page = reader.pages[i]
        if rotate:
            try:
                page.rotate(int(rotate))
            except Exception:
                pass
        writer.add_page(page)
    if options.get("compress") or options.get("optimize"):
        try:
            for page in writer.pages:
                page.compress_content_streams()
        except Exception:
            pass
    with open(out_path, "wb") as fh:
        writer.write(fh)


def _image_to_pdf(src_path, out_path, options):
    from PIL import Image
    im = Image.open(src_path)
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    dpi = float(options.get("dpi") or 96)
    im.save(out_path, "PDF", resolution=dpi)


def _text_source_to_pdf(src_path, src_fmt, out_path):
    from .data_engine import _read_text, html_to_text, md_to_text
    text = _read_text(src_path)
    if src_fmt == "html":
        text = html_to_text(text)
    elif src_fmt == "md":
        text = md_to_text(text)
    _plain_text_to_pdf(text, out_path)


def _plain_text_to_pdf(text, out_path):
    if not _HAVE_REPORTLAB:
        raise ConversionError("reportlab is not installed")
    import html as _html
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(out_path, pagesize=A4, leftMargin=18 * mm,
                            rightMargin=18 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
    story = []
    for block in text.split("\n"):
        safe = _html.escape(block.rstrip())
        if not safe:
            story.append(Spacer(1, 6))
        else:
            story.append(Paragraph(safe, styles["BodyText"]))
    if not story:
        story = [Paragraph("&nbsp;", styles["BodyText"])]
    doc.build(story)


def _pdf_to_txt(src_path, out_path):
    if fitz is not None:
        with fitz.open(src_path) as doc:
            text = "\n\n".join(page.get_text() for page in doc)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return
    if PdfReader is not None:
        reader = PdfReader(src_path)
        text = "\n\n".join((p.extract_text() or "") for p in reader.pages)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return
    raise ConversionError("No PDF reader available")


def _pdf_to_html(src_path, out_path):
    if fitz is not None:
        with fitz.open(src_path) as doc:
            parts = [page.get_text("html") for page in doc]
        body = "\n<hr/>\n".join(parts)
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write('<!DOCTYPE html>\n<html><head><meta charset="utf-8"></head>\n'
                     f"<body>\n{body}\n</body></html>\n")
        return
    _pdf_to_txt(src_path, out_path + ".txt")
    from .data_engine import text_to_html
    with open(out_path + ".txt", encoding="utf-8") as fh:
        text = fh.read()
    os.remove(out_path + ".txt")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text_to_html(text))


def _pdf_to_images(src_path, dst_fmt, out_path, options):
    if fitz is None:
        raise ConversionError("PyMuPDF (pymupdf) is required to render PDF pages")
    from PIL import Image
    import io as _io
    dpi = int(options.get("dpi") or 150)
    page_opt = options.get("page")
    with fitz.open(src_path) as doc:
        total = doc.page_count
        if page_opt and str(page_opt) != "all":
            single = max(1, int(page_opt))
            indices = [single - 1]
            zip_all = False
        elif total == 1:
            indices = [0]
            zip_all = False
        else:
            indices = list(range(total))
            zip_all = True

        def render(idx: int) -> bytes:
            pix = doc[idx].get_pixmap(dpi=dpi)
            img = Image.frombytes("RGB" if pix.n < 4 else "RGBA",
                                  (pix.width, pix.height), pix.samples)
            if dst_fmt == "jpg" and img.mode != "RGB":
                img = img.convert("RGB")
            buf = _io.BytesIO()
            fmt = {"jpg": "JPEG", "png": "PNG", "webp": "WEBP"}[dst_fmt]
            kw = {"quality": int(options.get("quality") or 90)} if dst_fmt == "jpg" else {}
            img.save(buf, format=fmt, **kw)
            return buf.getvalue()

        if not zip_all:
            with open(out_path, "wb") as fh:
                fh.write(render(indices[0]))
            return
        base = os.path.splitext(os.path.basename(src_path))[0]
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
            for idx in indices:
                z.writestr(f"{base}_page{idx + 1}.{dst_fmt}", render(idx))


def _parse_ranges(spec, n: int) -> list[int]:
    if not spec:
        return list(range(n))
    out: list[int] = []
    for part in str(spec).split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            a = int(a) if a.strip() else 1
            b = int(b) if b.strip() else n
            out.extend(range(a - 1, b))
        else:
            out.append(int(part) - 1)
    return [i for i in out if 0 <= i < n]
