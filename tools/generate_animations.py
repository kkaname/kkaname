"""Regenerate the three looping profile GIFs: python3 tools/generate_animations.py."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
W = 920
FRAMES = 36
BG = (8, 13, 25)
INK = (231, 235, 245)
MUTED = (154, 169, 190)
DIM = (103, 119, 145)
BLUE = (125, 160, 255)
LINE = (38, 49, 76)
FONTS = {
    "sans": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf"],
    "bold": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "DejaVuSans-Bold.ttf"],
    "mono": ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "DejaVuSansMono.ttf"],
}


def font(size: int, bold: bool = False, mono: bool = False) -> ImageFont.FreeTypeFont:
    family = "mono" if mono else "bold" if bold else "sans"
    for name in FONTS[family]:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def panel(h: int, label: str, title: str) -> Image.Image:
    im = Image.new("RGB", (W, h), (10, 15, 23))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, W - 2, h - 2), radius=22, fill=BG, outline=LINE, width=2)
    d.text((36, 31), label.upper(), font=font(11, mono=True), fill=DIM)
    d.text((36, 58), title, font=font(26, mono=True), fill=INK)
    for x in range(36, 885, 23):
        d.line((x, 108, x + 7, 108), fill=(28, 40, 63))
    d.text((822, h - 31), "@kkaname", font=font(10, mono=True), fill=DIM)
    return im


def save_loop(name: str, frames: list[Image.Image]) -> None:
    # One common palette stops colours from shifting between GIF frames.
    palette = frames[0].quantize(colors=192, method=Image.Quantize.MEDIANCUT)
    indexed = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in frames]
    path = OUT / name
    indexed[0].save(
        path, save_all=True, append_images=indexed[1:], duration=110,
        loop=0, optimize=True, disposal=1,
    )
    print(f"{path.relative_to(ROOT)}: {path.stat().st_size:,} bytes")


def hero() -> None:
    base = panel(360, "identity / living systems", "ayush / kkaname")
    d = ImageDraw.Draw(base)
    d.text((48, 137), "EMBEDDED  /  FIRMWARE  /  SYSTEMS", font=font(14, mono=True), fill=BLUE)
    d.text((48, 234), "and sharing the work in public.", font=font(22), fill=MUTED)
    d.text((48, 319), "17 repos    0 stars    740 contributions    7 followers",
           font=font(12, mono=True), fill=MUTED)
    frames = []
    for t in range(FRAMES):
        im = base.copy()
        draw = ImageDraw.Draw(im)
        phase = 2 * math.pi * t / FRAMES
        # Stepped extrusion makes the wordmark read like a moving 3D object.
        for depth in range(8, 0, -1):
            draw.text((49 + depth, 163 + depth // 2), "AYUSH",
                      font=font(59, bold=True), fill=(20 + depth * 3, 36 + depth * 3, 78 + depth * 5))
        glow = int(20 + 18 * (1 + math.sin(phase)) / 2)
        draw.text((49, 163), "AYUSH", font=font(59, bold=True),
                  fill=(193 + glow // 3, 209 + glow // 3, 238 + glow // 3))
        # Terminal cursor, orbit, sweep and a gentle breathing signal.
        if t % 10 < 6:
            draw.rounded_rectangle((280, 215, 291, 223), radius=2, fill=BLUE)
        for r in (79, 91):
            draw.ellipse((730 - r, 208 - r, 730 + r, 208 + r), outline=(43, 60, 99), width=1)
        draw.ellipse((668, 146, 792, 270), fill=(22, 34, 59), outline=(69, 91, 142), width=2)
        draw.text((691, 182), "A Y", font=font(24, mono=True), fill=(105, 139, 209))
        draw.text((692, 215), "< H >", font=font(24, mono=True), fill=BLUE)
        for offset in (0, 2.4, 4.3):
            a = phase + offset
            x, y = 730 + 91 * math.cos(a), 208 + 91 * math.sin(a)
            r = 3 if offset else 5
            draw.ellipse((x-r, y-r, x+r, y+r), fill=BLUE if not offset else (76, 106, 181))
        sx = 43 + (t * 20) % 515
        draw.line((sx, 282, sx + 55, 282), fill=(68, 102, 187), width=2)
        frames.append(im)
    save_loop("identity.gif", frames)


def constellation() -> None:
    base = panel(450, "project constellation", "A universe of work")
    d = ImageDraw.Draw(base)
    nodes = [(150, 239, 37, "microheap", "C"),
             (451, 206, 57, "atmega328p-", "C"),
             (743, 156, 38, "my_shell", "C"),
             (708, 325, 39, "chronos-rtos", "A")]
    edges = [(nodes[0], nodes[1]), (nodes[1], nodes[2]), (nodes[1], nodes[3])]
    for (x1, y1, *_), (x2, y2, *_) in edges:
        d.line((x1, y1, x2, y2), fill=(38, 54, 88), width=2)
    for x, y, r, name, kind in nodes:
        d.ellipse((x-r-10, y-r-10, x+r+10, y+r+10), outline=(31, 45, 74), width=2)
        d.ellipse((x-r, y-r, x+r, y+r), fill=(28, 37, 54), outline=(56, 75, 110), width=2)
        d.text((x-13, y-20), kind, font=font(31, bold=True, mono=True),
               fill=(194, 152, 53) if kind == "A" else MUTED)
        box = d.textbbox((0, 0), name, font=font(15, mono=True))
        d.text((x - (box[2]-box[0])/2, y+r+28), name, font=font(15, mono=True), fill=INK)
        info = ("Assembly" if kind == "A" else "C") + " · 0 stars"
        box = d.textbbox((0, 0), info, font=font(10, mono=True))
        d.text((x - (box[2]-box[0])/2, y+r+49), info, font=font(10, mono=True), fill=MUTED)
    d.text((355, 356), "baremetal-blinky", font=font(15, mono=True), fill=INK)
    frames = []
    for t in range(FRAMES):
        im = base.copy()
        draw = ImageDraw.Draw(im)
        p = t / FRAMES
        for idx, (start, end) in enumerate(edges):
            (x1,y1,*_), (x2,y2,*_) = start,end
            f = (p + idx/3) % 1
            x, y = x1+(x2-x1)*f, y1+(y2-y1)*f
            draw.ellipse((x-9,y-9,x+9,y+9), fill=(24,36,69))
            draw.ellipse((x-4,y-4,x+4,y+4), fill=BLUE)
        for i,(x,y,r,*_) in enumerate(nodes):
            a = 2*math.pi*(p+i/4)
            px,py=x+(r+11)*math.cos(a), y+(r+11)*math.sin(a)
            draw.ellipse((px-3,py-3,px+3,py+3),fill=(120,151,237))
        frames.append(im)
    save_loop("constellation.gif", frames)


def trail() -> None:
    base = panel(435, "contribution energy", "Every day leaves a trace")
    coords=[]
    d=ImageDraw.Draw(base)
    for col in range(53):
        for row in range(7):
            p=(col*71+row*31+col*row*17)%97
            x,y=35+col*16.25,155+row*25
            r=6 if p<2 else 3.8 if p<12 else 2
            fill=BLUE if p<2 else (76,107,187) if p<12 else (44,65,116) if p<30 else (23,36,67)
            d.ellipse((x-r,y-r,x+r,y+r),fill=fill)
            if p<30:coords.append((x,y,p))
    d.text((38,390),"740 contributions · brighter stars mark busier days",
           font=font(11,mono=True),fill=MUTED)
    frames=[]
    for t in range(FRAMES):
        im=base.copy()
        draw=ImageDraw.Draw(im)
        x_scan=37+(t/FRAMES)*840
        for x,y,p in coords:
            distance=abs(x-x_scan)
            if distance<38:
                radius=2.5+(38-distance)/15
                draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(130,166,255))
        draw.line((x_scan-60,368,x_scan,368),fill=BLUE,width=2)
        frames.append(im)
    save_loop("trail.gif",frames)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    hero()
    constellation()
    trail()
