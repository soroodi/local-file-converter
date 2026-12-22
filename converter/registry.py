"""The conversion registry ties together all engines."""

from __future__ import annotations

from . import formats as F
from .engines import default_engines

# preferred ordering of categories when listing targets
_CAT_ORDER = [
    F.IMAGE, F.VECTOR, F.AUDIO, F.VIDEO, F.DOCUMENT, F.SPREADSHEET,
    F.PRESENTATION, F.EBOOK, F.DATA, F.TEXT, F.ARCHIVE, F.FONT,
    F.ENCODING, F.OTHER,
]


class Registry:
    def __init__(self, engines=None):
        self.engines = engines if engines is not None else default_engines()
        self.engines.sort(key=lambda e: (e.priority, e.id))

    # -- queries ---------------------------------------------------------
    def available_engines(self):
        return [e for e in self.engines if e.is_available()]

    def targets(self, src_fmt: str) -> list[str]:
        if not src_fmt:
            return []
        src = F.canonical(src_fmt) or src_fmt
        found: set[str] = set()
        for engine in self.engines:
            if not engine.is_available():
                continue
            try:
                found |= engine.targets_for(src)
            except Exception:
                continue
        found &= set(F.FORMATS)
        return sorted(found, key=self._sort_key)

    def targets_detailed(self, src_fmt: str) -> list[dict]:
        out = []
        for cid in self.targets(src_fmt):
            meta = F.get(cid)
            if meta:
                out.append({k: meta[k] for k in ("id", "name", "cat", "ext", "mime")})
        return out

    def find_engine(self, src_fmt: str, dst_fmt: str):
        src = F.canonical(src_fmt) or src_fmt
        dst = F.canonical(dst_fmt) or dst_fmt
        for engine in self.engines:
            if not engine.is_available():
                continue
            try:
                if engine.supports(src, dst):
                    return engine
            except Exception:
                continue
        return None

    def engine_status(self) -> list[dict]:
        out = []
        for engine in self.engines:
            try:
                inputs = sorted(engine.input_formats())
                outputs = sorted(engine.output_formats())
            except Exception:
                inputs, outputs = [], []
            out.append({
                "id": engine.id,
                "label": engine.label,
                "available": engine.is_available(),
                "reason": "" if engine.is_available() else engine.reason_unavailable(),
                "inputs": inputs,
                "outputs": outputs,
            })
        return out

    @staticmethod
    def _sort_key(fmt: str):
        cat = F.category_of(fmt)
        try:
            cat_idx = _CAT_ORDER.index(cat)
        except ValueError:
            cat_idx = len(_CAT_ORDER)
        return (cat_idx, F.name_of(fmt).lower())
