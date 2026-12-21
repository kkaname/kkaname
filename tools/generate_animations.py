"""Regenerate the three looping profile GIFs: python3 tools/generate_animations.py."""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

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
    # A deliberate subject mask keeps the bright sea and sky out of the portrait.
    source = Image.open(OUT / "avatar-source.jpg").convert("RGB").resize((406, 406))
    subject = Image.new("L", source.size)
    silhouette = [
        (29, 406), (64, 341), (92, 288), (129, 244), (146, 213),
        (114, 179), (96, 138), (96, 97), (110, 55), (137, 27),
        (180, 13), (225, 14), (279, 36), (312, 75), (307, 107),
        (292, 124), (294, 146), (307, 166), (291, 179),
        (276, 190), (253, 214), (243, 250), (254, 406),
    ]
    ImageDraw.Draw(subject).polygon(silhouette, fill=255)
    subject = subject.filter(ImageFilter.GaussianBlur(3))
    edges = source.filter(ImageFilter.FIND_EDGES).convert("L")

    base = Image.new("RGB", (W, 520), (10, 15, 23))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((1, 1, W - 2, 518), radius=22, fill=BG, outline=LINE, width=2)
    d.text((38, 30), "LIVING IDENTITY  /  KKANAME", font=font(11, mono=True), fill=DIM)
    d.text((807, 30), "@kkaname", font=font(10, mono=True), fill=DIM)
    d.text((48, 121), "HELLO, WORLD. I'M", font=font(12, mono=True), fill=DIM)

    # Stippled lowercase name, like the small character-based wordmark in the reference.
    word = Image.new("L", (345, 92))
    ImageDraw.Draw(word).text((0, -7), "ayush", font=font(69, bold=True), fill=255)
    for y in range(4, 84, 4):
        for x in range(3, 343, 4):
            if word.getpixel((x, y)) > 100:
                shade = (148, 156, 181) if (x * 13 + y * 7) % 17 < 5 else (191, 202, 223)
                d.ellipse((48+x, 161+y, 49+x, 162+y), fill=shade)

    d.text((48, 335), "C / SWIG / C++", font=font(17, mono=True), fill=INK)
    d.text((48, 365), "On the public internet", font=font(12, mono=True), fill=MUTED)
    d.line((38, 424, 882, 424), fill=LINE, width=1)
    columns = [("REPOSITORIES", "17"), ("STARS", "0"), ("CONTRIBUTIONS", "740"), ("FOLLOWERS", "7")]
    for i, (label, count) in enumerate(columns):
        x = 40 + i * 218
        d.text((x, 447), label, font=font(10, mono=True), fill=DIM)
        d.text((x, 469), count, font=font(29, mono=True), fill=INK)
        if i < 3:
            d.ellipse((x + 182, 457, x + 186, 461), fill=(58, 68, 97))
    d.text((829, 501), "@kkaname", font=font(10, mono=True), fill=DIM)

    # Sample the actual profile picture into tiny characters. The mask and the
    # face/shirt palette preserve the right-facing silhouette in a dark card.
    glyphs = []
    char_map = ".,:;+=*#%@"
    portrait_left, portrait_top, portrait_size = 549, 65, 328
    for py in range(portrait_top, portrait_top + portrait_size, 8):
        for px in range(portrait_left, portrait_left + portrait_size, 6):
            sx = min(405, int((px - portrait_left) * 406 / portrait_size))
            sy = min(405, int((py - portrait_top) * 406 / portrait_size))
            if (px - 714) ** 2 + (py - 229) ** 2 > 150 ** 2:
                continue
            if subject.getpixel((sx, sy)) < 96:
                continue
            r, g, b = source.getpixel((sx, sy))
            light = (0.22 * r + 0.72 * g + 0.06 * b) / 255
            detail = edges.getpixel((sx, sy)) / 255
            idx = min(9, max(1, round((1-light)*7 + detail*2)))
            char = char_map[idx]
            if sy > 229 and sx < 263:
                color = (68, 125 + int(light*28), 151 + int(light*19))
            elif sx > 169 and sy < 260 and sy > 102:
                color = (122 + int(light*46), 104 + int(light*27), 107 + int(light*22))
            else:
                color = (81 + int(light*31), 91 + int(light*37), 120 + int(light*40))
            glyphs.append((px, py, char, color))
            d.text((px, py), char, font=font(8, mono=True), fill=color)

    frames = []
    for t in range(FRAMES):
        im = base.copy()
        draw = ImageDraw.Draw(im)
        phase = 2 * math.pi * t / FRAMES
        # The image stays recognizable while a scan glints over the glyphs.
        scan_x = portrait_left + (t * 13) % portrait_size
        for px, py, char, color in glyphs:
            if abs(px - scan_x) < 8 and (px + 3 * py) % 7 < 3:
                draw.text((px, py), char, font=font(8, mono=True),
                          fill=tuple(min(255, c + 70) for c in color))
        for radius in (159, 170):
            draw.ellipse((714-radius, 229-radius, 714+radius, 229+radius),
                         outline=(30, 42, 67), width=1)
        draw.arc((555, 70, 873, 388), start=200+t*4, end=265+t*4,
                 fill=(77, 104, 164), width=2)
        draw.arc((544, 59, 884, 399), start=25-t*3, end=65-t*3,
                 fill=(51, 70, 115), width=1)
        for angle_shift in (0, 2.45, 4.8):
            angle = phase + angle_shift
            px = 714 + 165*math.cos(angle)
            py = 229 + 165*math.sin(angle)
            rr = 3 if angle_shift else 4
            draw.ellipse((px-rr, py-rr, px+rr, py+rr),
                         fill=(95, 131, 217) if not angle_shift else (48, 71, 128))
        # A tiny moving reflection under the wordmark suggests a live signal.
        sx = 48 + (t * 11) % 295
        draw.line((sx, 284, sx + 35, 284), fill=(72, 98, 163), width=2)
        frames.append(im)
    save_loop("identity.gif", frames)
    frames[0].save(OUT / "identity-still.png", optimize=True)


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
