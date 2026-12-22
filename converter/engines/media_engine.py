"""Audio / video conversion engine backed by FFmpeg.

The FFmpeg build is expected either on the ``PATH`` or bundled under
``tools/ffmpeg/`` in the project directory.
"""

from __future__ import annotations

import os
import shutil

import paths
from .. import formats as F
from .base import BaseEngine, ConversionError, run


def find_binary(name: str) -> str | None:
    exe = name + (".exe" if os.name == "nt" else "")
    candidates = []
    for tools in paths.tools_dirs():
        candidates += [
            os.path.join(tools, "ffmpeg", "bin", exe),
            os.path.join(tools, "ffmpeg", exe),
            os.path.join(tools, "ffmpeg", "ffmpeg-master-latest-win64-gpl", "bin", exe),
            os.path.join(tools, exe),
        ]
    for c in candidates:
        if os.path.exists(c):
            return c
    return shutil.which(name)


FFMPEG = find_binary("ffmpeg")
FFPROBE = find_binary("ffprobe")


def refresh() -> str | None:
    """Re-detect FFmpeg (used after an on-demand install)."""
    global FFMPEG, FFPROBE
    FFMPEG = find_binary("ffmpeg")
    FFPROBE = find_binary("ffprobe")
    return FFMPEG

AUDIO_IDS = {i for i, m in F.FORMATS.items() if m["cat"] == F.AUDIO}
VIDEO_IDS = {i for i, m in F.FORMATS.items() if m["cat"] == F.VIDEO}
IMAGE_IDS = {i for i, m in F.FORMATS.items() if m["cat"] == F.IMAGE}
_FRAME_TARGETS = {"gif", "webp", "jpg", "png", "bmp", "tiff"}
_AUDIO_IN_CONTAINER = {"mp4", "mkv", "webm", "mov", "avi"}


class MediaEngine(BaseEngine):
    id = "media"
    label = "FFmpeg (audio/video)"
    priority = 20

    def is_available(self) -> bool:
        if not FFMPEG:
            refresh()
        return bool(FFMPEG)

    def reason_unavailable(self) -> str:
        return "ffmpeg not found (put a build in tools/ffmpeg/ or install it)"

    def input_formats(self) -> set[str]:
        return set(AUDIO_IDS | VIDEO_IDS | IMAGE_IDS)

    def output_formats(self) -> set[str]:
        return set(AUDIO_IDS | VIDEO_IDS | _FRAME_TARGETS)

    def targets_for(self, fmt: str) -> set[str]:
        if not self.is_available():
            return set()
        if fmt in VIDEO_IDS:
            targets = set(VIDEO_IDS) | set(AUDIO_IDS) | set(_FRAME_TARGETS)
        elif fmt in AUDIO_IDS:
            targets = set(AUDIO_IDS) | set(_AUDIO_IN_CONTAINER)
        elif fmt in IMAGE_IDS:
            targets = set(VIDEO_IDS) | {"gif"}
        else:
            return set()
        targets -= {fmt}
        targets &= set(F.FORMATS)
        return targets

    def convert(self, src_path, src_fmt, dst_fmt, options, out_path):
        if not FFMPEG:
            refresh()
        if not FFMPEG:
            raise ConversionError("FFmpeg is not available")

        is_img_src = src_fmt in IMAGE_IDS
        making_video = dst_fmt in VIDEO_IDS or dst_fmt == "gif"

        cmd = [FFMPEG, "-hide_banner", "-loglevel", "error", "-y"]
        if is_img_src and making_video:
            fps = options.get("framerate") or 25
            cmd += ["-loop", "1", "-framerate", str(fps)]
        cmd += ["-i", src_path]

        start = options.get("start")
        if start:
            cmd += ["-ss", str(start)]
        duration = options.get("duration")
        if is_img_src and making_video and not duration:
            duration = 5
        if duration:
            cmd += ["-t", str(duration)]

        if dst_fmt in AUDIO_IDS:
            cmd += ["-vn"]

        extracting_frame = dst_fmt in IMAGE_IDS and dst_fmt != "gif"
        if extracting_frame:
            cmd += ["-frames:v", "1"]

        # video filters
        vf = []
        scale = options.get("scale") or options.get("resolution")
        if scale:
            vf.append(f"scale={scale}")
        elif is_img_src and making_video:
            vf.append("scale=trunc(iw/2)*2:trunc(ih/2)*2")
        if vf and dst_fmt not in AUDIO_IDS:
            cmd += ["-vf", ",".join(vf)]

        if dst_fmt not in AUDIO_IDS:
            if options.get("video_codec"):
                cmd += ["-c:v", options["video_codec"]]
            if options.get("video_bitrate"):
                cmd += ["-b:v", str(options["video_bitrate"])]
            if options.get("crf"):
                cmd += ["-crf", str(options["crf"])]
            if (is_img_src and making_video) or dst_fmt in ("mp4", "webm"):
                cmd += ["-pix_fmt", "yuv420p"]
        if options.get("audio_codec"):
            cmd += ["-c:a", options["audio_codec"]]
        if options.get("audio_bitrate"):
            cmd += ["-b:a", str(options["audio_bitrate"])]

        cmd += [out_path]

        proc = run(cmd, timeout=3600)
        if proc.returncode != 0:
            err = (proc.stderr or b"").decode("utf-8", "ignore").strip()
            tail = "\n".join(err.splitlines()[-6:])
            raise ConversionError(f"FFmpeg failed: {tail or 'unknown error'}")
        if not os.path.exists(out_path) or os.path.getsize(out_path) == 0:
            raise ConversionError("FFmpeg produced no output")
