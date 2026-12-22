"""Structured-data and text conversion engine (pure standard library, with
optional accelerators if available).

Handles JSON, YAML, TOML, XML, INI, .properties, JSONL, CSV, TSV and the
markup/text family (Markdown, HTML, plain text, reStructuredText).
"""

from __future__ import annotations

import configparser
import csv
import io
import json
import os
import re
import tomllib
from xml.etree import ElementTree as ET

from .base import BaseEngine, ConversionError

STRUCT = {"json", "jsonl", "yaml", "toml", "xml", "ini", "properties"}
TABLE = {"csv", "tsv"}
TEXT = {"txt", "md", "html", "rst"}

try:
    import yaml  # type: ignore
except Exception:
    yaml = None
try:
    import xmltodict  # type: ignore
except Exception:
    xmltodict = None
try:
    import markdown as _markdown  # type: ignore
except Exception:
    _markdown = None
try:
    from bs4 import BeautifulSoup  # type: ignore
except Exception:
    BeautifulSoup = None
try:
    import chardet  # type: ignore
except Exception:
    chardet = None
try:
    import tomli_w  # type: ignore
except Exception:
    tomli_w = None


def _read_text(path: str) -> str:
    with open(path, "rb") as fh:
        raw = fh.read()
    for enc in ("utf-8-sig", "utf-8"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    if chardet is not None:
        try:
            enc = chardet.detect(raw).get("encoding")
            if enc:
                return raw.decode(enc, "replace")
        except Exception:
            pass
    return raw.decode("utf-8", "replace")


def _write_text(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


# --------------------------------------------------------------------------
# structured (de)serialisation
# --------------------------------------------------------------------------
def parse_struct(path: str, fmt: str):
    text = _read_text(path)
    if fmt == "json":
        return json.loads(text)
    if fmt == "jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    if fmt == "yaml":
        if yaml is None:
            raise ConversionError("PyYAML is not installed")
        return yaml.safe_load(text)
    if fmt == "toml":
        return tomllib.loads(text)
    if fmt == "ini":
        cp = configparser.ConfigParser()
        cp.read_string(text)
        if cp.sections():
            return {s: dict(cp[s]) for s in cp.sections()}
        return dict(cp.defaults())
    if fmt == "properties":
        out = {}
        for line in text.splitlines():
            line = line.strip()
            if not line or line.startswith(("#", "!")):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
            elif ":" in line:
                k, v = line.split(":", 1)
            else:
                k, v = line, ""
            out[k.strip()] = v.strip()
        return out
    if fmt == "xml":
        if xmltodict is not None:
            return xmltodict.parse(text)
        return _et_to_obj(ET.fromstring(text))
    raise ConversionError(f"Cannot parse {fmt}")


def dump_struct(obj, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(obj, indent=2, ensure_ascii=False)
    if fmt == "jsonl":
        rows = obj if isinstance(obj, list) else [obj]
        return "\n".join(json.dumps(r, ensure_ascii=False) for r in rows)
    if fmt == "yaml":
        if yaml is None:
            raise ConversionError("PyYAML is not installed")
        return yaml.safe_dump(obj, allow_unicode=True, sort_keys=False, default_flow_style=False)
    if fmt == "toml":
        if tomli_w is not None:
            return tomli_w.dumps(obj)
        return _simple_toml(obj)
    if fmt == "ini":
        return _dump_ini(obj)
    if fmt == "properties":
        return _dump_properties(obj)
    if fmt == "xml":
        if xmltodict is not None:
            return xmltodict.unparse(_prepare_xml_obj(obj), pretty=True)
        return _obj_to_xml(obj)
    raise ConversionError(f"Cannot write {fmt}")


def _prepare_xml_obj(obj):
    """xmltodict needs exactly one root element; wrap otherwise."""
    if isinstance(obj, dict) and len(obj) == 1:
        return obj
    if isinstance(obj, list):
        return {"root": {"item": obj}}
    return {"root": obj}


def _et_to_obj(elem):
    children = list(elem)
    if not children:
        return {elem.tag: (elem.text or "").strip()}
    out = {}
    for child in children:
        out.update(_et_to_obj(child))
    return {elem.tag: out}


def _obj_to_xml(obj) -> str:
    if not isinstance(obj, dict) or len(obj) != 1:
        root_name = "root"
        payload = obj
    else:
        root_name, payload = next(iter(obj.items()))
    root = _build_xml(root_name, payload)
    _indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode")


def _build_xml(tag, value):
    el = ET.Element(str(tag))
    if isinstance(value, dict):
        for k, v in value.items():
            el.append(_build_xml(k, v))
    elif isinstance(value, list):
        for item in value:
            el.append(_build_xml("item", item))
    else:
        el.text = "" if value is None else str(value)
    return el


def _indent(elem, level=0):
    pad = "\n" + "  " * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = pad + "  "
        for child in elem:
            _indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = pad
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = pad


def _simple_toml(obj) -> str:
    def emit(table, prefix=""):
        lines = []
        scalars = {k: v for k, v in table.items() if not isinstance(v, dict)}
        subs = {k: v for k, v in table.items() if isinstance(v, dict)}
        for k, v in scalars.items():
            lines.append(f"{k} = {_toml_value(v)}")
        for k, v in subs.items():
            lines.append("")
            lines.append(f"[{prefix}{k}]")
            lines.extend(emit(v, f"{prefix}{k}."))
        return lines
    return "\n".join(emit(obj)).strip() + "\n"


def _toml_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    if isinstance(v, list):
        return "[" + ", ".join(_toml_value(x) for x in v) + "]"
    return json.dumps(str(v), ensure_ascii=False)


def _dump_ini(obj) -> str:
    cp = configparser.ConfigParser()
    if isinstance(obj, dict) and all(isinstance(v, dict) for v in obj.values()):
        for section, values in obj.items():
            cp[str(section)] = {str(k): _ini_val(v) for k, v in values.items()}
    else:
        cp["DEFAULT"] = {str(k): _ini_val(v) for k, v in (obj or {}).items()}
    buf = io.StringIO()
    cp.write(buf)
    return buf.getvalue()


def _ini_val(v):
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return "" if v is None else str(v)


def _dump_properties(obj) -> str:
    lines = []
    for k, v in (obj or {}).items():
        if isinstance(v, (dict, list)):
            v = json.dumps(v, ensure_ascii=False)
        lines.append(f"{k}={'' if v is None else v}")
    return "\n".join(lines) + "\n"


# --------------------------------------------------------------------------
# tables
# --------------------------------------------------------------------------
def read_table(path: str, fmt: str) -> list[list[str]]:
    text = _read_text(path)
    delim = "," if fmt == "csv" else "\t"
    reader = csv.reader(io.StringIO(text), delimiter=delim)
    return [row for row in reader]


def write_table(rows: list[list[str]], fmt: str) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter="," if fmt == "csv" else "\t",
                        lineterminator="\n")
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


def table_to_records(rows: list[list[str]]) -> list[dict]:
    if not rows:
        return []
    header = [h.strip() for h in rows[0]]
    out = []
    for row in rows[1:]:
        out.append({header[i] if i < len(header) else f"col{i}": (row[i] if i < len(row) else "")
                    for i in range(max(len(header), len(row)))})
    return out


def records_to_table(obj) -> list[list[str]]:
    if isinstance(obj, dict):
        obj = [obj]
    if not isinstance(obj, list):
        obj = [{"value": obj}]
    if obj and isinstance(obj[0], dict):
        header = list(obj[0].keys())
    elif obj and isinstance(obj[0], list):
        return [[str(c) for c in r] for r in obj]
    else:
        return [["value"]] + [[str(r)] for r in obj]
    rows = [header]
    for rec in obj:
        if isinstance(rec, dict):
            rows.append([_cell(rec.get(h, "")) for h in header])
        else:
            rows.append([_cell(rec)])
    return rows


def _cell(v):
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return "" if v is None else str(v)


# --------------------------------------------------------------------------
# markup / text
# --------------------------------------------------------------------------
def md_to_html(text: str) -> str:
    if _markdown is not None:
        return _markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
    raise ConversionError("The 'markdown' package is not installed")


def html_to_text(html: str) -> str:
    if BeautifulSoup is None:
        return re.sub(r"<[^>]+>", "", html)
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "head"]):
        tag.decompose()
    return soup.get_text("\n")


def html_to_md(html: str) -> str:
    if BeautifulSoup is None:
        return re.sub(r"<[^>]+>", "", html)
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "head"]):
        tag.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    for h in soup.find_all(re.compile(r"^h[1-6]$")):
        lvl = int(h.name[1])
        h.replace_with("\n" + "#" * lvl + " " + h.get_text(" ", strip=True) + "\n")
    for a in soup.find_all("a"):
        href = a.get("href", "")
        a.replace_with(f"[{a.get_text(strip=True)}]({href})")
    for li in soup.find_all("li"):
        li.replace_with("- " + li.get_text(" ", strip=True) + "\n")
    for code in soup.find_all("code"):
        code.replace_with("`" + code.get_text() + "`")
    text = soup.get_text("")
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def md_to_text(md: str) -> str:
    try:
        return html_to_text(md_to_html(md))
    except ConversionError:
        return re.sub(r"[*_`#>]+", "", md)


def text_to_html(txt: str) -> str:
    import html as _html
    body = "\n".join(f"<p>{_html.escape(p)}</p>" for p in txt.split("\n\n"))
    return ("<!DOCTYPE html>\n<html>\n<head><meta charset=\"utf-8\"></head>\n"
            f"<body>\n{body}\n</body>\n</html>\n")


class DataEngine(BaseEngine):
    id = "data"
    label = "Data & text"
    priority = 40

    def is_available(self) -> bool:
        return True

    def input_formats(self) -> set[str]:
        return STRUCT | TABLE | TEXT

    def output_formats(self) -> set[str]:
        return STRUCT | TABLE | TEXT

    def targets_for(self, fmt: str) -> set[str]:
        if fmt in STRUCT:
            return (STRUCT | TABLE | TEXT) - {fmt}
        if fmt in TABLE:
            return (TABLE | STRUCT | {"txt", "html", "md"}) - {fmt}
        if fmt in TEXT:
            return (TEXT | TABLE) - {fmt}
        return set()

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if src_fmt in STRUCT and dst_fmt in STRUCT:
            obj = parse_struct(src_path, src_fmt)
            _write_text(out_path, dump_struct(obj, dst_fmt))
        elif src_fmt in STRUCT and dst_fmt in TABLE:
            obj = parse_struct(src_path, src_fmt)
            _write_text(out_path, write_table(records_to_table(obj), dst_fmt))
        elif src_fmt in STRUCT and dst_fmt in TEXT:
            obj = parse_struct(src_path, src_fmt)
            if dst_fmt == "txt":
                if isinstance(obj, (dict, list)):
                    _write_text(out_path, json.dumps(obj, indent=2, ensure_ascii=False))
                else:
                    _write_text(out_path, str(obj))
            elif dst_fmt == "html":
                as_json = json.dumps(obj, indent=2, ensure_ascii=False)
                _write_text(out_path, text_to_html(as_json))
            elif dst_fmt == "md":
                _write_text(out_path, "```json\n" + json.dumps(obj, indent=2, ensure_ascii=False) + "\n```\n")
            else:
                raise ConversionError(f"Unsupported target {dst_fmt}")
        elif src_fmt in TABLE and dst_fmt in TABLE:
            rows = read_table(src_path, src_fmt)
            _write_text(out_path, write_table(rows, dst_fmt))
        elif src_fmt in TABLE and dst_fmt in STRUCT:
            rows = read_table(src_path, src_fmt)
            data = table_to_records(rows)
            if dst_fmt in ("ini", "properties", "toml") and data:
                data = data[0] if len(data) == 1 else {r.get(list(r)[0], str(i)): r
                                                       for i, r in enumerate(data)}
            _write_text(out_path, dump_struct(data, dst_fmt))
        elif src_fmt in TABLE and dst_fmt in TEXT:
            rows = read_table(src_path, src_fmt)
            if dst_fmt == "html":
                head = rows[0] if rows else []
                body = rows[1:] if rows else []
                th = "".join(f"<th>{c}</th>" for c in head)
                trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body)
                _write_text(out_path, f"<table>\n<tr>{th}</tr>\n{trs}\n</table>\n")
            elif dst_fmt == "txt":
                _write_text(out_path, "\n".join("\t".join(r) for r in rows))
            elif dst_fmt == "md":
                head = rows[0] if rows else []
                body = rows[1:] if rows else []
                md = "| " + " | ".join(head) + " |\n"
                md += "| " + " | ".join("---" for _ in head) + " |\n"
                for r in body:
                    md += "| " + " | ".join(r) + " |\n"
                _write_text(out_path, md)
        elif src_fmt in TEXT and dst_fmt in TEXT:
            text = _read_text(src_path)
            if src_fmt == dst_fmt:
                _write_text(out_path, text)
            elif dst_fmt == "html":
                if src_fmt == "md":
                    _write_text(out_path, md_to_html(text))
                elif src_fmt == "txt":
                    _write_text(out_path, text_to_html(text))
                else:
                    _write_text(out_path, text_to_html(text))
            elif dst_fmt == "md":
                if src_fmt == "html":
                    _write_text(out_path, html_to_md(text))
                else:
                    _write_text(out_path, text)
            elif dst_fmt == "txt":
                if src_fmt == "html":
                    _write_text(out_path, html_to_text(text))
                elif src_fmt == "md":
                    _write_text(out_path, md_to_text(text))
                else:
                    _write_text(out_path, text)
            else:
                _write_text(out_path, text)
        else:
            raise ConversionError(f"Unsupported conversion {src_fmt} -> {dst_fmt}")
