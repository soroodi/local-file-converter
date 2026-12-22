"""Image conversion engine backed by Pillow.

Supports every format Pillow can read/write (png, jpg, gif, webp, tiff, bmp,
ico, tga, pcx, ppm, dds, avif, jp2, psd, ...).
"""

from __future__ import annotations

from PIL import Image

from .. import formats as F
from .base import BaseEngine, ConversionError

# Pillow can only *read* these with external helpers (Ghostscript), so we do
# not advertise them as readable inputs; the dedicated PDF engine covers them.
_READ_EXCLUDE = {"pdf", "eps", "ps", "ai"}

# Targets that cannot store an alpha channel -> flatten onto a background.
_NO_ALPHA = {
    "jpg", "bmp", "ppm", "pgm", "pbm", "pcx", "msp", "sgi", "pdf",
    "eps", "hdr", "fits", "im",
}


class ImageEngine(BaseEngine):
    id = "image"
    label = "Pillow (image)"
    priority = 10

    def __init__(self):
        self._read: set[str] = set()
        self._write: set[str] = set()
        self._id_to_pil: dict[str, str] = {}
        self._available = False
        self._error = ""
        self._probe()

    def _probe(self) -> None:
        try:
            Image.init()
            for ext, name in Image.registered_extensions().items():
                cid = F.canonical(ext.lstrip("."))
                if not cid:
                    continue
                if name in Image.OPEN and cid not in _READ_EXCLUDE:
                    self._read.add(cid)
                if name in Image.SAVE and cid not in _READ_EXCLUDE:
                    self._write.add(cid)
                    self._id_to_pil.setdefault(cid, name)
            self._read &= set(F.FORMATS)
            self._write &= set(F.FORMATS)
            self._available = bool(self._read and self._write)
        except Exception as exc:  # pragma: no cover
            self._error = str(exc)
            self._available = False

    # -- capability ------------------------------------------------------
    def is_available(self) -> bool:
        return self._available

    def reason_unavailable(self) -> str:
        return self._error or "Pillow not installed"

    def input_formats(self) -> set[str]:
        return set(self._read)

    def output_formats(self) -> set[str]:
        return set(self._write)

    # -- helpers ---------------------------------------------------------
    @staticmethod
    def _resize(im: Image.Image, options: dict) -> Image.Image:
        w = options.get("width")
        h = options.get("height")
        try:
            w = int(w) if w else None
            h = int(h) if h else None
        except (TypeError, ValueError):
            w = h = None
        if not w and not h:
            return im
        ow, oh = im.size
        if w and h:
            size = (w, h)
        elif w:
            size = (w, max(1, round(oh * w / ow)))
        else:
            size = (max(1, round(ow * h / oh)), h)
        resample = Image.LANCZOS if hasattr(Image, "LANCZOS") else Image.BICUBIC
        return im.resize(size, resample)

    @staticmethod
    def _flatten(im: Image.Image, options: dict) -> Image.Image:
        bg = options.get("background", "#ffffff")
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            rgba = im.convert("RGBA")
            base = Image.new("RGB", rgba.size, _parse_color(bg))
            base.paste(rgba, mask=rgba.split()[-1])
            return base
        if im.mode not in ("RGB", "L"):
            return im.convert("RGB")
        return im

    def _prepare(self, im: Image.Image, dst: str, options: dict) -> Image.Image:
        im = self._resize(im, options)
        if dst in _NO_ALPHA:
            im = self._flatten(im, options)
        if dst in ("jpg",) and im.mode == "RGBA":
            im = self._flatten(im, options)
        if dst in ("ico",) and im.mode != "RGBA":
            im = im.convert("RGBA")
        if options.get("rotate"):
            try:
                im = im.rotate(float(options["rotate"]), expand=True,
                               fillcolor=options.get("background", "#ffffff"))
            except Exception:
                pass
        if options.get("grayscale"):
            im = im.convert("L")
        return im

    # -- execution -------------------------------------------------------
    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        Image.MAX_IMAGE_PIXELS = None
        try:
            im = Image.open(src_path)
        except Exception as exc:
            raise ConversionError(f"Cannot open image: {exc}") from exc

        pil_name = self._id_to_pil.get(dst_fmt)
        if not pil_name:
            raise ConversionError(f"Pillow cannot write {dst_fmt}")

        frames = getattr(im, "n_frames", 1)
        multi = frames > 1 and pil_name in ("GIF", "TIFF", "WEBP", "PDF", "PNG")

        kw = self._save_kwargs(pil_name, options)

        if multi:
            images = []
            for i in range(frames):
                im.seek(i)
                images.append(self._prepare(im.convert("RGBA"), dst_fmt, options))
            first, rest = images[0], images[1:]
            if pil_name == "GIF":
                first = first.convert("P", palette=Image.ADAPTIVE) if first.mode != "P" else first
                rest = [r.convert("P", palette=Image.ADAPTIVE) if r.mode != "P" else r for r in rest]
                kw.setdefault("loop", 0)
                kw.setdefault("duration", im.info.get("duration", 100))
            first.save(out_path, format=pil_name, save_all=True, append_images=rest, **kw)
        else:
            if frames > 1:
                im.seek(0)
            prepared = self._prepare(im, dst_fmt, options)
            if dst_fmt == "ico":
                kw.setdefault("sizes", [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)])
            prepared.save(out_path, format=pil_name, **kw)

    @staticmethod
    def _save_kwargs(pil_name: str, options: dict) -> dict:
        kw: dict = {}
        try:
            q = int(options.get("quality") or 0)
        except (TypeError, ValueError):
            q = 0
        if pil_name == "JPEG":
            kw.update(quality=q or 90, optimize=True, progressive=True)
        elif pil_name == "WEBP":
            kw.update(quality=q or 80, method=6)
        elif pil_name == "PNG":
            kw.update(optimize=True, compress_level=int(options.get("compress_level", 6)))
        elif pil_name == "AVIF":
            kw.update(quality=q or 60)
        elif pil_name == "TIFF":
            kw.update(compression=options.get("tiff_compression", "tiff_deflate"))
        elif pil_name == "JPEG2000":
            kw.update(quality_mode="rates", quality_layers=[q or 20])
        dpi = options.get("dpi")
        if dpi:
            try:
                d = int(dpi)
                kw["dpi"] = (d, d)
            except (TypeError, ValueError):
                pass
        return kw


def _parse_color(value: str):
    value = (value or "#ffffff").strip()
    if value.startswith("#"):
        hexv = value[1:]
        if len(hexv) == 3:
            hexv = "".join(c * 2 for c in hexv)
        if len(hexv) == 6:
            try:
                return tuple(int(hexv[i:i + 2], 16) for i in (0, 2, 4))
            except ValueError:
                pass
    named = {
        "white": (255, 255, 255), "black": (0, 0, 0), "red": (255, 0, 0),
        "green": (0, 128, 0), "blue": (0, 0, 255), "transparent": (255, 255, 255),
        "gray": (128, 128, 128), "grey": (128, 128, 128),
    }
    return named.get(value.lower(), (255, 255, 255))
