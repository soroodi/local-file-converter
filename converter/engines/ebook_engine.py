"""Ebook engine: EPUB <-> HTML / TXT / Markdown using the standard library
(plus BeautifulSoup / markdown when available)."""

from __future__ import annotations

import posixpath
import uuid
import zipfile
from xml.etree import ElementTree as ET

from .base import BaseEngine, ConversionError
from .data_engine import _read_text, _write_text, html_to_md, html_to_text, md_to_html, text_to_html

TEXT_FMTS = {"html", "txt", "md"}


class EbookEngine(BaseEngine):
    id = "ebook"
    label = "Ebooks (EPUB)"
    priority = 45

    def is_available(self) -> bool:
        return True

    def input_formats(self) -> set[str]:
        return {"epub"} | TEXT_FMTS

    def output_formats(self) -> set[str]:
        return {"epub"} | TEXT_FMTS

    def targets_for(self, fmt: str) -> set[str]:
        if fmt == "epub":
            return {"html", "txt", "md"}
        if fmt in TEXT_FMTS:
            return {"epub"}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if src_fmt == "epub":
            html = _epub_to_html(src_path)
            if dst_fmt == "html":
                _write_text(out_path, html)
            elif dst_fmt == "txt":
                _write_text(out_path, html_to_text(html))
            elif dst_fmt == "md":
                _write_text(out_path, html_to_md(html))
            else:
                raise ConversionError(f"Unsupported target {dst_fmt}")
        elif src_fmt in TEXT_FMTS and dst_fmt == "epub":
            text = _read_text(src_path)
            if src_fmt == "md":
                body = md_to_html(text)
            elif src_fmt == "txt":
                body = text_to_html(text)
            else:
                body = text
            title = options.get("title") or "Converted Document"
            _write_epub(body, out_path, title)
        else:
            raise ConversionError(f"Unsupported conversion {src_fmt} -> {dst_fmt}")


def _epub_to_html(path: str) -> str:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        opf = None
        if "META-INF/container.xml" in names:
            try:
                root = ET.fromstring(z.read("META-INF/container.xml"))
                for el in root.iter():
                    if el.tag.endswith("rootfile"):
                        opf = el.attrib.get("full-path")
                        break
            except ET.ParseError:
                pass
        docs: list[str] = []
        if opf and opf in names:
            base = posixpath.dirname(opf)
            try:
                opfroot = ET.fromstring(z.read(opf))
            except ET.ParseError:
                opfroot = None
            if opfroot is not None:
                manifest = {}
                spine = []
                for el in opfroot.iter():
                    if el.tag.endswith("item"):
                        manifest[el.attrib.get("id")] = el.attrib.get("href")
                    elif el.tag.endswith("itemref"):
                        spine.append(el.attrib.get("idref"))
                for idref in spine:
                    href = manifest.get(idref)
                    if href:
                        full = posixpath.normpath(posixpath.join(base, href)) if base else href
                        docs.append(full)
        if not docs:
            docs = [n for n in names if n.lower().endswith((".xhtml", ".html", ".htm"))]
        chunks = []
        for d in docs:
            try:
                chunks.append(z.read(d).decode("utf-8", "ignore"))
            except KeyError:
                continue
    body = "\n<hr/>\n".join(chunks)
    return ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"></head>\n'
            f"<body>\n{body}\n</body></html>\n")


def _write_epub(body_html: str, out_path: str, title: str) -> None:
    import html as _html
    uid = "urn:uuid:" + str(uuid.uuid4())
    safe_title = _html.escape(title)
    # strip a full html document down to its body if present
    lower = body_html.lower()
    if "<body" in lower:
        start = lower.find("<body")
        start = body_html.find(">", start) + 1
        end = lower.rfind("</body>")
        chapter_inner = body_html[start:end if end != -1 else len(body_html)]
    else:
        chapter_inner = body_html

    chapter = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml">\n<head><meta charset="utf-8"/>'
        f"<title>{safe_title}</title></head>\n<body>\n{chapter_inner}\n</body>\n</html>\n"
    )
    container = (
        '<?xml version="1.0"?>\n'
        '<container version="1.0" '
        'xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" '
        'media-type="application/oebps-package+xml"/></rootfiles></container>\n'
    )
    opf = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="2.0" unique-identifier="bookid">\n'
        '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'<dc:title>{safe_title}</dc:title>\n'
        '<dc:language>en</dc:language>\n'
        f'<dc:identifier id="bookid">{uid}</dc:identifier>\n'
        "</metadata>\n"
        '<manifest>\n'
        '<item id="chapter1" href="chapter1.xhtml" media-type="application/xhtml+xml"/>\n'
        "</manifest>\n"
        '<spine><itemref idref="chapter1"/></spine>\n</package>\n'
    )
    with zipfile.ZipFile(out_path, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container)
        z.writestr("OEBPS/content.opf", opf)
        z.writestr("OEBPS/chapter1.xhtml", chapter)
