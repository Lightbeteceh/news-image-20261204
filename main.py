"""THE DAILY GLOBE — news-image-20261204.

Draws one 1024x1024 newspaper page summing up Friday 4 December 2026's
world news, from stories.json beside this file. Standard library only,
plus Pillow when it is available; without Pillow (or with an unreadable
stories.json) it falls back to copying the entry.png beside this file, so
a run still exits 0 with identical bytes.

Output directory chain: MAKEFUN_OUTPUT_DIR, then /output, then the folder
holding this file. Never writes into the repository folder directly when
an earlier directory in the chain is usable.
"""

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY_NAME = "entry.png"

PAPER = (248, 242, 226)
CARD = (255, 253, 246)
INK = (25, 25, 25)
MUTED = (107, 98, 82)
RED = (158, 27, 27)
BLUE = (29, 78, 121)
RULE = (25, 25, 25)
HAIR = (216, 205, 178)
SKY = (38, 68, 110)
SEA = (18, 90, 110)
TEAL = (24, 130, 140)

W, H = 1024, 1024


def out_dir():
    """First writable directory of the output chain."""
    cands = []
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        cands.append(env)
    cands.append("/output")
    cands.append(HERE)
    for cand in cands:
        try:
            os.makedirs(cand, exist_ok=True)
            probe = os.path.join(cand, ".makefun_write_probe")
            with open(probe, "wb") as fh:
                fh.write(b"1")
            os.remove(probe)
            return cand
        except Exception:
            continue
    return HERE


def copy_fallback(dest):
    src = os.path.join(HERE, ENTRY_NAME)
    if os.path.isfile(src):
        shutil.copyfile(src, os.path.join(dest, ENTRY_NAME))
        return True
    return False


def load_stories():
    with open(os.path.join(HERE, "stories.json"), "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not (data.get("leads") and data.get("cards") and data.get("also")):
        raise ValueError("stories.json is missing sections")
    return data


def draw_page():
    from PIL import Image, ImageDraw, ImageFont

    def font(size, bold=False):
        name = "LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf"
        path = os.path.join(HERE, "fonts", name)
        if os.path.isfile(path):
            return ImageFont.truetype(path, size)
        return ImageFont.load_default(size)

    def text_w(text, fnt):
        return fnt.getlength(text)

    def shrink_to_fit(text, fnt_size, bold, max_w, floor=8):
        size = fnt_size
        while size > floor:
            fnt = font(size, bold)
            if text_w(text, fnt) <= max_w:
                return fnt
            size -= 1
        return font(floor, bold)

    def wrap(text, fnt, max_w):
        words = text.split()
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if text_w(trial, fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def draw_lines(drw, lines, x, y, fnt, fill, leading):
        for line in lines:
            drw.text((x, y), line, font=fnt, fill=fill)
            y += leading
        return y

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    data = load_stories()
    mx = 24
    right = W - mx

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 4], fill=INK)
    mast = font(46, True)
    title = data["masthead"]
    d.text(((W - text_w(title, mast)) / 2, 12), title, font=mast, fill=INK)
    sub = font(11, True)
    tagline = "S U M M I N G   U P   T H E   W O R L D ' S   N E W S   I N   O N E   I M A G E"
    d.text(((W - text_w(tagline, sub)) / 2, 66), tagline, font=sub, fill=MUTED)
    d.line([mx, 86, right, 86], fill=INK, width=2)
    d.line([mx, 90, right, 90], fill=INK, width=1)

    # ---- dateline strip -------------------------------------------------
    dl = font(12, True)
    d.text((mx, 96), data["dateline"], font=dl, fill=INK)
    d.text((mx, 96), data["dateline"], font=dl, fill=INK)
    rnote = "ALL TIMES UTC  •  38 STORIES  •  VERIFIED 07:30 WIB 5 DEC"
    d.text((right - text_w(rnote, dl), 96), rnote, font=dl, fill=MUTED)
    d.line([mx, 114, right, 114], fill=INK, width=1)

    # ---- lead illustrations --------------------------------------------
    def burst(drw, cx, cy, r1, r2, fill):
        import math
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            r = r1 if i % 2 == 0 else r2
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        drw.polygon(pts, fill=fill)

    def tile_kyiv(box):
        x0, y0, x1, y1 = box
        d.rectangle(box, fill=(24, 32, 56))
        for sx in (x0 + 30, x0 + 90, x0 + 150, x0 + 210, x0 + 265):
            d.ellipse([sx, y0 + 18, sx + 3, y0 + 21], fill=(220, 220, 200))
        d.rectangle([x0, y1 - 78, x1, y1], fill=(16, 20, 36))
        for bx, bw, bh in ((x0 + 8, 52, 92), (x0 + 68, 44, 66),
                           (x0 + 120, 58, 108), (x0 + 186, 46, 78),
                           (x0 + 240, 54, 96)):
            d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(38, 46, 74))
            for wy in range(y1 - bh + 10, y1 - 8, 16):
                for wx in range(bx + 8, bx + bw - 8, 16):
                    d.rectangle([wx, wy, wx + 6, wy + 8], fill=(240, 200, 90))
        burst(d, x0 + 150, y0 + 62, 52, 22, (240, 120, 30))
        burst(d, x0 + 150, y0 + 62, 30, 12, (250, 200, 80))
        d.ellipse([x0 + 96, y0 + 84, x0 + 140, y0 + 116], fill=(120, 120, 125))
        d.ellipse([x0 + 160, y0 + 92, x0 + 208, y0 + 120], fill=(100, 100, 105))

    def tile_hormuz(box):
        x0, y0, x1, y1 = box
        d.rectangle(box, fill=(214, 164, 96))
        d.ellipse([x1 - 66, y0 + 14, x1 - 26, y0 + 54], fill=(245, 220, 150))
        d.rectangle([x0, y0 + 96, x1, y1], fill=SEA)
        for wy in range(y0 + 106, y1 - 6, 14):
            d.line([x0 + 6, wy, x1 - 6, wy], fill=TEAL, width=2)
        d.rectangle([x0 + 44, y0 + 58, x0 + 252, y0 + 92], fill=(30, 30, 34))
        d.rectangle([x0 + 60, y0 + 40, x0 + 96, y0 + 58], fill=(30, 30, 34))
        d.rectangle([x0 + 200, y0 + 44, x0 + 214, y0 + 58], fill=(30, 30, 34))
        d.rectangle([x0 + 44, y0 + 92, x0 + 252, y0 + 98], fill=(158, 27, 27))
        burst(d, x0 + 150, y0 + 52, 46, 20, (240, 110, 25))
        burst(d, x0 + 150, y0 + 52, 26, 11, (250, 195, 70))
        d.ellipse([x0 + 236, y0 + 74, x0 + 262, y0 + 96], fill=(90, 90, 95))
        d.ellipse([x0 + 248, y0 + 60, x0 + 276, y0 + 84], fill=(110, 110, 115))
        for mx_ in (x0 + 90, x0 + 150, x0 + 210):
            d.ellipse([mx_ - 5, y0 + 118, mx_ + 5, y0 + 128], fill=(20, 20, 24))
            d.line([mx_ - 9, y0 + 112, mx_ + 9, y0 + 134], fill=(20, 20, 24), width=1)

    def tile_kim(box):
        x0, y0, x1, y1 = box
        d.rectangle(box, fill=(196, 222, 236))
        d.polygon([(x0, y1 - 70), (x0 + 70, y0 + 30), (x0 + 140, y1 - 70)],
                  fill=(120, 150, 170))
        d.polygon([(x0 + 110, y1 - 70), (x0 + 200, y0 + 44), (x0 + 290, y1 - 70)],
                  fill=(96, 128, 152))
        d.rectangle([x0, y1 - 70, x1, y1], fill=(104, 138, 96))
        d.rectangle([x0 + 22, y0 + 92, x0 + 278, y0 + 138], fill=(28, 96, 52))
        d.rectangle([x0 + 22, y0 + 92, x0 + 278, y0 + 100], fill=(20, 70, 38))
        for wx in range(x0 + 34, x0 + 270, 26):
            d.rectangle([wx, y0 + 108, wx + 14, y0 + 124], fill=(250, 225, 140))
        d.line([x0, y1 - 22, x1, y1 - 22], fill=(60, 60, 60), width=3)
        d.line([x0, y1 - 12, x1, y1 - 12], fill=(60, 60, 60), width=3)
        for tx in range(x0 + 10, x1 - 6, 22):
            d.line([tx, y1 - 24, tx, y1 - 10], fill=(60, 60, 60), width=2)
        d.ellipse([x0 + 240, y0 + 12, x0 + 272, y0 + 44], fill=(250, 230, 140))

    def tile_stocks(box):
        x0, y0, x1, y1 = box
        d.rectangle(box, fill=(24, 32, 56))
        for gy in range(y0 + 30, y1 - 10, 28):
            d.line([x0 + 8, gy, x1 - 8, gy], fill=(52, 64, 96), width=1)
        for bx, bh in ((x0 + 26, 40), (x0 + 62, 58), (x0 + 98, 46),
                       (x0 + 134, 76), (x0 + 170, 62), (x0 + 206, 96),
                       (x0 + 242, 118)):
            d.rectangle([bx, y1 - 26 - bh, bx + 24, y1 - 26], fill=(158, 27, 27))
        pts = [(x0 + 30, y0 + 44), (x0 + 80, y0 + 62), (x0 + 130, y0 + 56),
               (x0 + 180, y0 + 88), (x0 + 230, y0 + 96), (x0 + 278, y0 + 128)]
        d.line(pts, fill=(240, 120, 30), width=4)
        for px, py in pts:
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(250, 200, 80))
        d.polygon([(x1 - 52, y0 + 18), (x1 - 22, y0 + 18), (x1 - 37, y0 + 44)],
                  fill=(240, 60, 40))
        d.rectangle([x1 - 41, y0 + 18, x1 - 33, y0 + 52], fill=(240, 60, 40))

    tiles = {"kyiv": tile_kyiv, "hormuz": tile_hormuz, "kim": tile_kim,
             "stocks": tile_stocks}

    # ---- three lead cards ----------------------------------------------
    col_w = 312
    gap = 16
    lead_top, lead_h = 122, 424
    for i, lead in enumerate(data["leads"]):
        x0 = mx + i * (col_w + gap)
        x1 = x0 + col_w
        d.rectangle([x0, lead_top, x1, lead_top + lead_h], fill=CARD,
                    outline=RULE, width=1)
        illo = (x0 + 1, lead_top + 1, x1 - 1, lead_top + 195)
        tiles[lead["art"]](illo)
        d.rectangle(illo, outline=RULE, width=1)
        ky = lead_top + 205
        kf = font(11, True)
        d.text((x0 + 10, ky), lead["kicker"], font=kf, fill=RED)
        tag = lead["tag"]
        tf = font(10, True)
        tw = text_w(tag, tf)
        d.rectangle([x1 - 12 - tw - 8, ky - 1, x1 - 10, ky + 15],
                    outline=RED, width=1)
        d.text((x1 - 11 - tw - 4, ky + 1), tag, font=tf, fill=RED)
        hy = ky + 20
        hf = font(20, True)
        hl = wrap(lead["headline"], hf, col_w - 20)
        hy = draw_lines(d, hl[:2], x0 + 10, hy, hf, INK, 24)
        d.line([x0 + 10, hy + 2, x1 - 10, hy + 2], fill=HAIR, width=1)
        bf = font(12, False)
        bl = wrap(lead["body"], bf, col_w - 20)
        draw_lines(d, bl, x0 + 10, hy + 8, bf, INK, 16)

    # ---- ten small cards, 5 + 5 -----------------------------------------
    small_top = 558
    row_h = 46
    half_w = 488
    thumbs = {"eco": ((29, 78, 121), "E"), "sudan": ((158, 27, 27), "S"),
              "gaza": ((18, 90, 110), "G"), "riemann": ((90, 60, 140), "R"),
              "india": ((180, 110, 20), "I"), "quake": ((110, 80, 40), "Q"),
              "chess": ((40, 40, 40), "C"), "nvidia": ((30, 120, 60), "N"),
              "elnino": ((220, 130, 30), "E"), "bitcoin": ((240, 150, 30), "B"),
              "kim": ((28, 96, 52), "K"), "poland": ((200, 40, 40), "P"),
              "duterte": ((120, 40, 90), "D"), "oil": ((18, 90, 110), "O")}
    for i, card in enumerate(data["cards"]):
        col = i % 2
        row = i // 2
        x0 = mx + col * (half_w + 16)
        y0 = small_top + row * row_h
        d.rectangle([x0, y0, x0 + half_w, y0 + row_h - 2], fill=CARD,
                    outline=HAIR, width=1)
        color, glyph = thumbs[card["art"]]
        d.rectangle([x0 + 2, y0 + 2, x0 + 42, y0 + row_h - 4], fill=color)
        gf = font(20, True)
        d.text((x0 + 14, y0 + 9), glyph, font=gf, fill=(255, 255, 255))
        tx = x0 + 50
        hf = shrink_to_fit(card["headline"], 13, True, half_w - 58)
        d.text((tx, y0 + 3), card["headline"], font=hf, fill=INK)
        tf = font(9, True)
        tw = text_w(card["tag"], tf)
        d.text((x0 + half_w - tw - 8, y0 + 5), card["tag"], font=tf, fill=RED)
        bf = font(10, False)
        bl = wrap(card["body"], bf, half_w - 58)
        draw_lines(d, bl[:2], tx, y0 + 21, bf, MUTED, 12)

    # ---- ALSO ON ---------------------------------------------------------
    ay = small_top + 5 * row_h + 10
    af = font(12, True)
    d.text((mx, ay), "ALSO ON — FRIDAY 4 DECEMBER", font=af, fill=INK)
    d.line([mx, ay + 18, right, ay + 18], fill=INK, width=1)
    col_w2 = 310
    gap2 = 10
    rows = 9
    for i, item in enumerate(data["also"]):
        col = i // rows
        row = i % rows
        x0 = mx + col * (col_w2 + gap2)
        y0 = ay + 24 + row * 14
        fnt = shrink_to_fit("•  " + item, 10, False, col_w2, floor=8)
        d.text((x0, y0), "•  " + item, font=fnt, fill=INK)

    # ---- markets strip ---------------------------------------------------
    my = ay + 24 + rows * 14 + 8
    d.rectangle([mx, my, right, my + 24], fill=(25, 25, 25))
    mf = shrink_to_fit(data["markets"], 12, True, right - mx - 16)
    d.text(((W - text_w(data["markets"], mf)) / 2, my + 5),
           data["markets"], font=mf, fill=(248, 242, 226))

    # ---- DATE CHECK ------------------------------------------------------
    cy = my + 30
    d.rectangle([mx, cy, right, cy + 40], outline=RED, width=2)
    cf = font(10, False)
    cl = wrap(data["datecheck"], cf, right - mx - 20)
    draw_lines(d, cl[:2], mx + 10, cy + 6, cf, INK, 13)
    return img


def main():
    dest = out_dir()
    try:
        img = draw_page()
    except Exception:
        if copy_fallback(dest):
            return 0
        raise
    target = os.path.join(dest, ENTRY_NAME)
    try:
        img.save(target, format="PNG")
    except Exception:
        if copy_fallback(dest):
            return 0
        raise
    size = os.path.getsize(target)
    if size > 1048576:
        print("picture cap: entry.png is over 1 MiB", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
