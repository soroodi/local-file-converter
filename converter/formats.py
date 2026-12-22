"""Central catalog of file formats known to the converter.

Every conversion target/source is identified by a short canonical ``id``
(usually the canonical lowercase file extension, e.g. ``jpg``, ``pdf``,
``mp4``).  Aliases map alternative extensions to that id.
"""

from __future__ import annotations

# --------------------------------------------------------------------------
# Categories
# --------------------------------------------------------------------------
IMAGE = "image"
AUDIO = "audio"
VIDEO = "video"
DOCUMENT = "document"
SPREADSHEET = "spreadsheet"
PRESENTATION = "presentation"
EBOOK = "ebook"
ARCHIVE = "archive"
DATA = "data"
TEXT = "text"
FONT = "font"
VECTOR = "vector"
ENCODING = "encoding"
OTHER = "other"

# Human friendly (English) names for categories; the UI translates them.
CATEGORY_LABELS = {
    IMAGE: "Image",
    AUDIO: "Audio",
    VIDEO: "Video",
    DOCUMENT: "Document",
    SPREADSHEET: "Spreadsheet",
    PRESENTATION: "Presentation",
    EBOOK: "Ebook",
    ARCHIVE: "Archive",
    DATA: "Data",
    TEXT: "Text",
    FONT: "Font",
    VECTOR: "Vector",
    ENCODING: "Encoding",
    OTHER: "Other",
}


def _f(name, ext, mime, cat, aliases=()):
    return {
        "name": name,
        "ext": ext,
        "mime": mime,
        "cat": cat,
        "aliases": list(aliases),
    }


# --------------------------------------------------------------------------
# Format catalog
# --------------------------------------------------------------------------
FORMATS = {
    # ----------------------------- images --------------------------------
    "jpg": _f("JPEG Image", "jpg", "image/jpeg", IMAGE, ["jpeg", "jpe", "jfif", "jif"]),
    "png": _f("PNG Image", "png", "image/png", IMAGE),
    "gif": _f("GIF Image", "gif", "image/gif", IMAGE),
    "bmp": _f("BMP Bitmap", "bmp", "image/bmp", IMAGE, ["dib"]),
    "tiff": _f("TIFF Image", "tiff", "image/tiff", IMAGE, ["tif"]),
    "webp": _f("WebP Image", "webp", "image/webp", IMAGE),
    "ico": _f("Windows Icon", "ico", "image/x-icon", IMAGE, ["cur"]),
    "tga": _f("Targa Image", "tga", "image/x-tga", IMAGE, ["icb", "vda", "vst"]),
    "pcx": _f("PCX Image", "pcx", "image/x-pcx", IMAGE),
    "ppm": _f("Portable Pixmap", "ppm", "image/x-portable-pixmap", IMAGE, ["pnm"]),
    "pgm": _f("Portable Graymap", "pgm", "image/x-portable-graymap", IMAGE),
    "pbm": _f("Portable Bitmap", "pbm", "image/x-portable-bitmap", IMAGE),
    "dds": _f("DDS Texture", "dds", "image/vnd-ms.dds", IMAGE),
    "avif": _f("AVIF Image", "avif", "image/avif", IMAGE),
    "jp2": _f("JPEG 2000", "jp2", "image/jp2", IMAGE, ["j2k", "jpf", "jpx", "jpm"]),
    "psd": _f("Photoshop Image", "psd", "image/vnd.adobe.photoshop", IMAGE),
    "hdr": _f("Radiance HDR", "hdr", "image/vnd.radiance", IMAGE),
    "exr": _f("OpenEXR Image", "exr", "image/x-exr", IMAGE),
    "qoi": _f("QOI Image", "qoi", "image/qoi", IMAGE),
    "sgi": _f("SGI Image", "sgi", "image/x-sgi", IMAGE, ["rgb"]),
    "xbm": _f("X BitMap", "xbm", "image/x-xbitmap", IMAGE),
    "xpm": _f("X PixMap", "xpm", "image/x-xpixmap", IMAGE),
    "msp": _f("MSP Image", "msp", "image/x-msp", IMAGE),
    "im": _f("IM Image", "im", "image/x-im", IMAGE),
    "fits": _f("FITS Image", "fits", "image/fits", IMAGE, ["fit", "fts"]),
    "dcm": _f("DICOM Image", "dcm", "application/dicom", IMAGE, ["dicom"]),
    "heic": _f("HEIC Image", "heic", "image/heic", IMAGE, ["heif"]),

    # ----------------------------- audio ---------------------------------
    "mp3": _f("MP3 Audio", "mp3", "audio/mpeg", AUDIO),
    "aac": _f("AAC Audio", "aac", "audio/aac", AUDIO),
    "m4a": _f("M4A Audio", "m4a", "audio/mp4", AUDIO),
    "ogg": _f("Ogg Vorbis", "ogg", "audio/ogg", AUDIO, ["oga"]),
    "opus": _f("Opus Audio", "opus", "audio/opus", AUDIO),
    "wav": _f("WAV Audio", "wav", "audio/wav", AUDIO, ["wave"]),
    "flac": _f("FLAC Audio", "flac", "audio/flac", AUDIO),
    "wma": _f("WMA Audio", "wma", "audio/x-ms-wma", AUDIO),
    "ac3": _f("AC-3 Audio", "ac3", "audio/ac3", AUDIO),
    "aiff": _f("AIFF Audio", "aiff", "audio/aiff", AUDIO, ["aif", "aifc"]),
    "au": _f("AU Audio", "au", "audio/basic", AUDIO, ["snd"]),
    "amr": _f("AMR Audio", "amr", "audio/amr", AUDIO),
    "m4b": _f("M4B Audiobook", "m4b", "audio/mp4", AUDIO),
    "ape": _f("Monkey's Audio", "ape", "audio/x-ape", AUDIO),
    "mp2": _f("MP2 Audio", "mp2", "audio/mpeg", AUDIO),
    "mka": _f("MKA Audio", "mka", "audio/x-matroska", AUDIO),
    "caf": _f("CAF Audio", "caf", "audio/x-caf", AUDIO),
    "wv": _f("WavPack Audio", "wv", "audio/x-wavpack", AUDIO),
    "ra": _f("RealAudio", "ra", "audio/x-realaudio", AUDIO),
    "dts": _f("DTS Audio", "dts", "audio/vnd.dts", AUDIO),
    "eac3": _f("E-AC-3 Audio", "eac3", "audio/eac3", AUDIO),

    # ----------------------------- video ---------------------------------
    "mp4": _f("MP4 Video", "mp4", "video/mp4", VIDEO),
    "m4v": _f("M4V Video", "m4v", "video/x-m4v", VIDEO),
    "mkv": _f("Matroska Video", "mkv", "video/x-matroska", VIDEO),
    "webm": _f("WebM Video", "webm", "video/webm", VIDEO),
    "avi": _f("AVI Video", "avi", "video/x-msvideo", VIDEO),
    "mov": _f("QuickTime Movie", "mov", "video/quicktime", VIDEO, ["qt"]),
    "wmv": _f("WMV Video", "wmv", "video/x-ms-wmv", VIDEO),
    "flv": _f("Flash Video", "flv", "video/x-flv", VIDEO),
    "mpg": _f("MPEG Video", "mpg", "video/mpeg", VIDEO, ["mpeg", "mpe", "m2v", "mpv"]),
    "ts": _f("MPEG Transport", "ts", "video/mp2t", VIDEO, ["m2ts", "mts"]),
    "3gp": _f("3GP Video", "3gp", "video/3gpp", VIDEO, ["3g2"]),
    "ogv": _f("Ogg Video", "ogv", "video/ogg", VIDEO),
    "vob": _f("DVD VOB", "vob", "video/dvd", VIDEO),
    "rm": _f("RealMedia", "rm", "application/vnd.rn-realmedia", VIDEO, ["rmvb"]),
    "asf": _f("ASF Video", "asf", "video/x-ms-asf", VIDEO),
    "dv": _f("DV Video", "dv", "video/x-dv", VIDEO),
    "mxf": _f("MXF Video", "mxf", "application/mxf", VIDEO),
    "y4m": _f("YUV4MPEG", "y4m", "video/x-yuv4mpeg", VIDEO),

    # --------------------------- documents -------------------------------
    "pdf": _f("PDF Document", "pdf", "application/pdf", DOCUMENT),
    "doc": _f("Word 97-2003", "doc", "application/msword", DOCUMENT),
    "docx": _f("Word Document", "docx",
               "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
               DOCUMENT),
    "odt": _f("OpenDocument Text", "odt",
              "application/vnd.oasis.opendocument.text", DOCUMENT),
    "rtf": _f("Rich Text", "rtf", "application/rtf", DOCUMENT),
    "txt": _f("Plain Text", "txt", "text/plain", TEXT, ["log"]),
    "html": _f("HTML Page", "html", "text/html", DOCUMENT, ["htm", "xhtml"]),
    "md": _f("Markdown", "md", "text/markdown", TEXT, ["markdown", "mkd"]),
    "rst": _f("reStructuredText", "rst", "text/x-rst", TEXT),
    "tex": _f("LaTeX Document", "tex", "application/x-tex", DOCUMENT),
    "latex": _f("LaTeX", "latex", "application/x-latex", DOCUMENT),

    # ---------------------------- ebooks ---------------------------------
    "epub": _f("EPUB Ebook", "epub", "application/epub+zip", EBOOK),
    "mobi": _f("MOBI Ebook", "mobi", "application/x-mobipocket-ebook", EBOOK),
    "azw3": _f("AZW3 Ebook", "azw3", "application/vnd.amazon.ebook", EBOOK, ["azw"]),
    "fb2": _f("FictionBook", "fb2", "application/x-fictionbook+xml", EBOOK),
    "lit": _f("Microsoft Reader", "lit", "application/x-ms-reader", EBOOK),
    "pdb": _f("PalmDOC", "pdb", "application/vnd.palm", EBOOK),
    "djvu": _f("DjVu Document", "djvu", "image/vnd.djvu", DOCUMENT),

    # -------------------------- spreadsheets -----------------------------
    "xls": _f("Excel 97-2003", "xls", "application/vnd.ms-excel", SPREADSHEET),
    "xlsx": _f("Excel Workbook", "xlsx",
               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
               SPREADSHEET),
    "ods": _f("OpenDocument Spreadsheet", "ods",
              "application/vnd.oasis.opendocument.spreadsheet", SPREADSHEET),
    "csv": _f("Comma-Separated Values", "csv", "text/csv", DATA),
    "tsv": _f("Tab-Separated Values", "tsv", "text/tab-separated-values", DATA),

    # -------------------------- presentations ----------------------------
    "ppt": _f("PowerPoint 97-2003", "ppt", "application/vnd.ms-powerpoint", PRESENTATION),
    "pptx": _f("PowerPoint Presentation", "pptx",
               "application/vnd.openxmlformats-officedocument.presentationml.presentation",
               PRESENTATION),
    "odp": _f("OpenDocument Presentation", "odp",
              "application/vnd.oasis.opendocument.presentation", PRESENTATION),

    # ----------------------------- archive -------------------------------
    "zip": _f("ZIP Archive", "zip", "application/zip", ARCHIVE),
    "tar": _f("TAR Archive", "tar", "application/x-tar", ARCHIVE),
    "gz": _f("GZip Archive", "gz", "application/gzip", ARCHIVE, ["gzip"]),
    "tgz": _f("Tar + GZip", "tgz", "application/gzip", ARCHIVE),
    "bz2": _f("BZip2 Archive", "bz2", "application/x-bzip2", ARCHIVE),
    "tbz2": _f("Tar + BZip2", "tbz2", "application/x-bzip2", ARCHIVE, ["tb2"]),
    "xz": _f("XZ Archive", "xz", "application/x-xz", ARCHIVE),
    "txz": _f("Tar + XZ", "txz", "application/x-xz", ARCHIVE),
    "lzma": _f("LZMA Archive", "lzma", "application/x-lzma", ARCHIVE),
    "7z": _f("7-Zip Archive", "7z", "application/x-7z-compressed", ARCHIVE),
    "rar": _f("RAR Archive", "rar", "application/vnd.rar", ARCHIVE),
    "zst": _f("Zstandard Archive", "zst", "application/zstd", ARCHIVE),
    "lz4": _f("LZ4 Archive", "lz4", "application/x-lz4", ARCHIVE),
    "cab": _f("Cabinet Archive", "cab", "application/vnd.ms-cab-compressed", ARCHIVE),
    "iso": _f("ISO Disc Image", "iso", "application/x-iso9660-image", ARCHIVE),

    # ------------------------------ data ---------------------------------
    "json": _f("JSON", "json", "application/json", DATA),
    "jsonl": _f("JSON Lines", "jsonl", "application/x-ndjson", DATA, ["ndjson"]),
    "yaml": _f("YAML", "yaml", "application/x-yaml", DATA, ["yml"]),
    "xml": _f("XML", "xml", "application/xml", DATA),
    "toml": _f("TOML", "toml", "application/toml", DATA),
    "ini": _f("INI Config", "ini", "text/plain", DATA, ["cfg", "conf"]),
    "properties": _f("Java Properties", "properties", "text/plain", DATA),
    "sql": _f("SQL Script", "sql", "application/sql", DATA),

    # ------------------------------ fonts --------------------------------
    "ttf": _f("TrueType Font", "ttf", "font/ttf", FONT),
    "otf": _f("OpenType Font", "otf", "font/otf", FONT),
    "woff": _f("WOFF Font", "woff", "font/woff", FONT),
    "woff2": _f("WOFF2 Font", "woff2", "font/woff2", FONT),
    "eot": _f("EOT Font", "eot", "application/vnd.ms-fontobject", FONT),

    # ----------------------------- vector --------------------------------
    "svg": _f("SVG Vector", "svg", "image/svg+xml", VECTOR),
    "eps": _f("Encapsulated PostScript", "eps", "application/postscript", VECTOR, ["ps"]),
    "ai": _f("Adobe Illustrator", "ai", "application/postscript", VECTOR),

    # --------------------------- encodings -------------------------------
    "base64": _f("Base64 Text", "b64", "text/plain", ENCODING),
    "hex": _f("Hexadecimal Text", "hex", "text/plain", ENCODING),
    "bin": _f("Binary Data", "bin", "application/octet-stream", OTHER),
}


# canonical id -> id (identity) plus every alias -> canonical id
ALIASES = {}
for _id, _meta in FORMATS.items():
    ALIASES[_id] = _id
    for _a in _meta["aliases"]:
        ALIASES[_a] = _id


def canonical(fmt: str | None) -> str | None:
    """Return the canonical format id for an extension/id/alias."""
    if not fmt:
        return None
    return ALIASES.get(fmt.strip().lower().lstrip("."))


def get(fmt: str | None) -> dict | None:
    cid = canonical(fmt)
    if cid is None:
        return None
    meta = dict(FORMATS[cid])
    meta["id"] = cid
    return meta


def exists(fmt: str | None) -> bool:
    return canonical(fmt) is not None


def ext_of(fmt: str | None) -> str:
    meta = get(fmt)
    return meta["ext"] if meta else (fmt or "bin")


def mime_of(fmt: str | None) -> str:
    meta = get(fmt)
    return meta["mime"] if meta else "application/octet-stream"


def category_of(fmt: str | None) -> str:
    meta = get(fmt)
    return meta["cat"] if meta else OTHER


def name_of(fmt: str | None) -> str:
    meta = get(fmt)
    return meta["name"] if meta else (fmt or "Binary").upper()


def all_ids() -> list[str]:
    return list(FORMATS.keys())
