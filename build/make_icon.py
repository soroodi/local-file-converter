"""Generate assets/icon.ico and assets/icon.png for the desktop build."""

from __future__ import annotations

import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")
os.makedirs(OUT, exist_ok=True)

S = 1024

# vertical gradient #635bff -> #21d4a7
top = (99, 91, 255)
bot = (33, 212, 167)
grad = Image.new("RGB", (1, S))
for y in range(S):
    t = y / (S - 1)
    grad.putpixel((0, y), (
        int(top[0] + (bot[0] - top[0]) * t),
        int(top[1] + (bot[1] - top[1]) * t),
        int(top[2] + (bot[2] - top[2]) * t),
    ))
grad = grad.resize((S, S))

mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.23), fill=255)

icon = Image.new("RGBA", (S, S), (0, 0, 0, 0))
icon.paste(grad, (0, 0), mask)

d = ImageDraw.Draw(icon)
white = (255, 255, 255, 255)


def sc(v: float) -> int:
    return int(v * S / 256)


# top arrow (pointing right)
d.rounded_rectangle([sc(60), sc(89), sc(178), sc(111)], radius=sc(11), fill=white)
d.polygon([(sc(170), sc(66)), (sc(170), sc(134)), (sc(208), sc(100))], fill=white)

# bottom arrow (pointing left)
d.rounded_rectangle([sc(78), sc(145), sc(196), sc(167)], radius=sc(11), fill=white)
d.polygon([(sc(86), sc(122)), (sc(86), sc(190)), (sc(48), sc(156))], fill=white)

final = icon.resize((256, 256), Image.LANCZOS)
final.save(os.path.join(OUT, "icon.png"))
final.save(os.path.join(OUT, "icon.ico"),
           sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("icons written to", OUT)
