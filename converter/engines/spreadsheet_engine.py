"""Spreadsheet engine backed by openpyxl: XLSX <-> CSV / TSV / JSON / HTML /
TXT / XML."""

from __future__ import annotations

import json

from .base import BaseEngine, ConversionError
from .data_engine import (
    _write_text,
    read_table,
    records_to_table,
    table_to_records,
    write_table,
)

try:
    import openpyxl  # type: ignore
except Exception:
    openpyxl = None


class SpreadsheetEngine(BaseEngine):
    id = "spreadsheet"
    label = "Spreadsheets (openpyxl)"
    priority = 25

    def is_available(self) -> bool:
        return openpyxl is not None

    def reason_unavailable(self) -> str:
        return "openpyxl is not installed"

    def input_formats(self) -> set[str]:
        return {"xlsx", "csv", "tsv", "json"}

    def output_formats(self) -> set[str]:
        return {"xlsx", "csv", "tsv", "json", "html", "txt", "xml"}

    def targets_for(self, fmt: str) -> set[str]:
        if fmt == "xlsx":
            return {"csv", "tsv", "json", "html", "txt", "xml"}
        if fmt in ("csv", "tsv", "json"):
            return {"xlsx"}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if openpyxl is None:
            raise ConversionError("openpyxl is not installed")
        if src_fmt == "xlsx":
            rows = _read_xlsx(src_path, options.get("sheet"))
            if dst_fmt in ("csv", "tsv"):
                _write_text(out_path, write_table(rows, dst_fmt))
            elif dst_fmt == "json":
                _write_text(out_path, json.dumps(table_to_records(rows),
                                                 indent=2, ensure_ascii=False))
            elif dst_fmt == "txt":
                _write_text(out_path, "\n".join("\t".join(r) for r in rows))
            elif dst_fmt == "html":
                head = rows[0] if rows else []
                body = rows[1:] if rows else []
                th = "".join(f"<th>{_esc(c)}</th>" for c in head)
                trs = "".join("<tr>" + "".join(f"<td>{_esc(c)}</td>" for c in r) + "</tr>"
                              for r in body)
                _write_text(out_path, f"<table>\n<tr>{th}</tr>\n{trs}\n</table>\n")
            elif dst_fmt == "xml":
                _write_text(out_path, _rows_to_xml(rows))
        elif src_fmt in ("csv", "tsv"):
            rows = read_table(src_path, src_fmt)
            _write_xlsx(rows, out_path)
        elif src_fmt == "json":
            with open(src_path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            rows = records_to_table(data)
            _write_xlsx(rows, out_path)
        else:
            raise ConversionError(f"Unsupported conversion {src_fmt} -> {dst_fmt}")


def _read_xlsx(path, sheet=None) -> list[list[str]]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        if sheet:
            ws = wb[sheet] if sheet in wb.sheetnames else wb[wb.sheetnames[0]]
        else:
            ws = wb[wb.sheetnames[0]]
        rows = []
        for row in ws.iter_rows(values_only=True):
            rows.append(["" if c is None else str(c) for c in row])
        return rows
    finally:
        wb.close()


def _write_xlsx(rows, path):
    wb = openpyxl.Workbook()
    ws = wb.active
    for row in rows:
        ws.append(row)
    wb.save(path)


def _rows_to_xml(rows) -> str:
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', "<rows>"]
    header = rows[0] if rows else []
    for row in rows[1:]:
        lines.append("  <row>")
        for i, cell in enumerate(row):
            tag = header[i] if i < len(header) and header[i] else f"col{i}"
            tag = "".join(ch if ch.isalnum() or ch in "_-." else "_" for ch in tag) or f"col{i}"
            lines.append(f"    <{tag}>{_esc(cell)}</{tag}>")
        lines.append("  </row>")
    lines.append("</rows>")
    return "\n".join(lines) + "\n"


def _esc(value) -> str:
    return (str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
