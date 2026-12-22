"""Conversion engines registry."""

from __future__ import annotations

from .archive_engine import ArchiveEngine
from .data_engine import DataEngine
from .ebook_engine import EbookEngine
from .encode_engine import EncodeEngine
from .font_engine import FontEngine
from .image_engine import ImageEngine
from .media_engine import MediaEngine
from .office_engine import OfficeEngine
from .pdf_engine import PdfEngine
from .spreadsheet_engine import SpreadsheetEngine
from .svg_engine import SvgEngine


def default_engines():
    return [
        ImageEngine(),
        MediaEngine(),
        PdfEngine(),
        EncodeEngine(),
        SpreadsheetEngine(),
        SvgEngine(),
        DataEngine(),
        EbookEngine(),
        ArchiveEngine(),
        FontEngine(),
        OfficeEngine(),
    ]


__all__ = [
    "ArchiveEngine", "DataEngine", "EbookEngine", "EncodeEngine", "FontEngine",
    "ImageEngine", "MediaEngine", "OfficeEngine", "PdfEngine",
    "SpreadsheetEngine", "SvgEngine", "default_engines",
]
