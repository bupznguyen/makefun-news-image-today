#!/usr/bin/env python3
"""THE SUNDAY BRIEF — one newspaper-style page summing up the world news
of Sunday 6 December 2026 (UTC).

Writes a single PNG to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png), at most 1024x1024 px and at most 1,048,576 bytes.
No network. All news text is embedded below. Stdlib + Pillow only.
"""

import os
import stat

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MAX_BYTES = 1_048_576

PAPER = (248, 243, 232)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
RED = (163, 51, 39)
GREY = (90, 86, 78)
CARD_BG = (255, 253, 247)
RULE = (26, 26, 26)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

DATE_LINE = "Sunday, 6 December 2026"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default(size=size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def dusk_scene(draw, x, y, w, h):
    """Lead illustration: a fighter jet over a strait at dusk, with a
    small rescue boat on the water below."""
    # Dusk sky: warm horizon band fading up into deep blue-purple.
    bands = 48
    top = (43, 48, 92)
    mid = (196, 94, 58)
    bot = (232, 158, 74)
    for i in range(bands):
        t = i / bands
        if t < 0.55:
            k = t / 0.55
            col = tuple(int(top[c] + (mid[c] - top[c]) * k) for c in range(3))
        else:
            k = (t - 0.55) / 0.45
            col = tuple(int(mid[c] + (bot[c] - mid[c]) * k) for c in range(3))
        yy = y + int(h * 0.62 * i / bands)
        draw.rectangle([x, yy, x + w, y + int(h * 0.62 * (i + 1) / bands) + 1],
                       fill=col)
    # Low sun and its glow.
    sx, sy = x + int(w * 0.74), y + int(h * 0.34)
    for r, col in ((46, (240, 190, 110)), (30, (244, 214, 140)),
                   (20, (252, 236, 180))):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=col)
    # Distant headland on the far shore.
    draw.polygon([(x, y + int(h * 0.62)), (x + int(w * 0.16), y + int(h * 0.44)),
                  (x + int(w * 0.34), y + int(h * 0.62))], fill=(52, 48, 84))
    draw.polygon([(x + w, y + int(h * 0.62)),
                  (x + int(w * 0.86), y + int(h * 0.50)),
                  (x + int(w * 0.68), y + int(h * 0.62))], fill=(52, 48, 84))
    # Sea.
    sea_y = y + int(h * 0.62)
    draw.rectangle([x, sea_y, x + w, y + h], fill=(28, 58, 86))
    for i in range(5):
        wy = sea_y + 10 + i * 14
        draw.line([(x + 20 + i * 30, wy), (x + 150 + i * 40, wy)],
                  fill=(120, 160, 200), width=2)
    # Sun's reflection on the water.
    for i in range(6):
        rw = 120 - i * 12
        ry = sea_y + 8 + i * 12
        draw.line([(sx - rw // 2, ry), (sx + rw // 2, ry)],
                  fill=(240, 190, 110), width=3)
    # Fighter jet silhouette, flying left to right across the dusk sky.
    # Nose points right; a swept delta wing drops below the fuselage and
    # a small tail fin rises at the rear.
    jx, jy, s = x + int(w * 0.30), y + int(h * 0.30), 1.0
    jet = [(jx - 140 * s, jy - 2 * s), (jx - 60 * s, jy - 9 * s),
           (jx + 40 * s, jy - 8 * s), (jx + 110 * s, jy - 2 * s),
           (jx + 150 * s, jy + 3 * s), (jx + 110 * s, jy + 8 * s),
           (jx + 30 * s, jy + 12 * s), (jx - 70 * s, jy + 10 * s),
           (jx - 140 * s, jy + 6 * s)]
    draw.polygon(jet, fill=(18, 18, 24))
    # Swept delta wing below the fuselage.
    draw.polygon([(jx + 20 * s, jy + 6 * s), (jx - 30 * s, jy + 54 * s),
                  (jx - 58 * s, jy + 54 * s), (jx - 30 * s, jy + 4 * s)],
                 fill=(18, 18, 24))
    # Tail fin at the rear.
    draw.polygon([(jx - 118 * s, jy - 4 * s), (jx - 104 * s, jy - 42 * s),
                  (jx - 88 * s, jy - 42 * s), (jx - 92 * s, jy - 2 * s)],
                 fill=(18, 18, 24))
    # Canopy glint and engine glow.
    draw.polygon([(jx + 62 * s, jy - 6 * s), (jx + 96 * s, jy - 3 * s),
                  (jx + 100 * s, jy + 2 * s), (jx + 62 * s, jy + 1 * s)],
                 fill=(140, 170, 210))
    draw.ellipse([jx - 148 * s, jy - 3 * s, jx - 136 * s, jy + 5 * s],
                 fill=(255, 170, 80))
    # Small rescue boat below, with a white wake.
    bx, by = x + int(w * 0.55), sea_y + int(h * 0.20)
    draw.polygon([(bx - 52, by), (bx + 52, by), (bx + 38, by + 16),
                  (bx - 38, by + 16)], fill=(200, 60, 40))
    draw.rectangle([bx - 16, by - 16, bx + 14, by], fill=(240, 240, 235))
    draw.rectangle([bx - 4, by - 30, bx + 2, by - 16], fill=(60, 60, 60))
    draw.ellipse([bx - 70, by + 12, bx - 40, by + 22], fill=(220, 230, 240))
    draw.ellipse([bx + 40, by + 12, bx + 78, by + 22], fill=(220, 230, 240))


def mini_mine(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(214, 178, 128))
    draw.polygon([(x, y + h), (x + int(w * 0.28), y + 6),
                  (x + int(w * 0.55), y + h)], fill=(146, 104, 62))
    draw.polygon([(x + int(w * 0.45), y + h), (x + int(w * 0.75), y + 2),
                  (x + w, y + h)], fill=(120, 86, 54))
    # Mine headframe tower, tall with cross beams and a winding wheel.
    tx = x + int(w * 0.62)
    draw.polygon([(tx - 18, y + h), (tx - 7, y + 4), (tx + 7, y + 4),
                  (tx + 18, y + h)], fill=(52, 40, 28))
    draw.line([(tx - 12, y + int(h * 0.55)), (tx + 12, y + int(h * 0.55))],
              fill=(52, 40, 28), width=3)
    draw.line([(tx - 7, y + 4), (tx + 26, y + 12)], fill=(52, 40, 28),
              width=3)
    draw.ellipse([tx + 18, y + 6, tx + 30, y + 18], fill=(52, 40, 28))
    draw.rectangle([x + int(w * 0.08), y + int(h * 0.60), x + int(w * 0.30),
                    y + h], fill=(90, 70, 50))
    draw.rectangle([x + int(w * 0.10), y + int(h * 0.66), x + int(w * 0.16),
                    y + int(h * 0.82)], fill=(240, 220, 160))


def mini_missile(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(24, 32, 58))
    for cx, cy in ((0.15, 0.25), (0.45, 0.15), (0.8, 0.3), (0.6, 0.55)):
        px, py = x + int(w * cx), y + int(h * cy)
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(240, 240, 220))
    # Rising missile with a smoke trail, met by a bright intercept burst.
    mx, my = x + int(w * 0.22), y + int(h * 0.92)
    draw.line([(mx, my), (mx + 52, my - 56)], fill=(210, 210, 200), width=4)
    draw.ellipse([mx + 8, my - 14, mx + 20, my - 2], fill=(190, 190, 180))
    draw.ellipse([mx + 26, my - 34, mx + 38, my - 22], fill=(200, 200, 190))
    draw.polygon([(mx + 48, my - 62), (mx + 62, my - 72), (mx + 64, my - 52)],
                 fill=(235, 235, 225))
    bx, by = x + int(w * 0.62), y + int(h * 0.30)
    for r, col in ((18, (255, 200, 90)), (11, (255, 230, 150)),
                   (5, (255, 255, 255))):
        draw.ellipse([bx - r, by - r, bx + r, by + r], fill=col)
    for dx, dy in ((-24, -6), (24, -8), (-18, 14), (20, 12), (0, -26)):
        draw.line([(bx, by), (bx + dx, by + dy)], fill=(255, 210, 110),
                  width=2)


def mini_flood(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(150, 175, 195))
    draw.rectangle([x, y, x + w, y + int(h * 0.38)], fill=(96, 118, 138))
    # Bold tents half-submerged in flood water.
    for cx, col in ((0.20, (196, 84, 48)), (0.52, (214, 150, 60)),
                    (0.84, (196, 84, 48))):
        tx = x + int(w * cx)
        draw.polygon([(tx - 42, y + int(h * 0.80)), (tx, y + int(h * 0.22)),
                      (tx + 42, y + int(h * 0.80))], fill=col,
                     outline=(60, 40, 25))
        draw.line([(tx - 12, y + int(h * 0.80)), (tx, y + int(h * 0.52)),
                   (tx + 12, y + int(h * 0.80))], fill=(60, 40, 25), width=2)
    draw.rectangle([x, y + int(h * 0.68), x + w, y + h], fill=(46, 88, 122))
    for i in range(3):
        wy = y + int(h * 0.76) + i * 8
        draw.line([(x + 12 + i * 26, wy), (x + 130 + i * 30, wy)],
                  fill=(150, 200, 225), width=2)


def mini_tunnel(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(58, 58, 64))
    # Tunnel mouth: a dark arch outline, a bold flame inside, road below.
    cx = x + w // 2
    draw.arc([cx - 70, y - 6, cx + 70, y + h + 26], 180, 360,
             fill=(16, 16, 18), width=10)
    draw.polygon([(cx - 30, y + h), (cx - 26, y + int(h * 0.55)),
                  (cx - 8, y + int(h * 0.30)), (cx + 6, y + int(h * 0.48)),
                  (cx + 26, y + int(h * 0.30)), (cx + 30, y + h)],
                 fill=(255, 140, 40))
    draw.polygon([(cx - 14, y + h), (cx - 10, y + int(h * 0.62)),
                  (cx, y + int(h * 0.48)), (cx + 12, y + int(h * 0.62)),
                  (cx + 14, y + h)], fill=(255, 214, 100))
    draw.polygon([(x, y + h), (cx - 44, y + int(h * 0.78)),
                  (cx + 44, y + int(h * 0.78)), (x + w, y + h)],
                 fill=(30, 30, 34))
    draw.line([(cx - 8, y + int(h * 0.84)), (cx - 3, y + h)],
              fill=(240, 220, 120), width=3)
    draw.line([(cx + 8, y + int(h * 0.84)), (cx + 3, y + h)],
              fill=(240, 220, 120), width=3)


CARDS = [
    {
        "kicker": "PAKISTAN",
        "headline": "Gunmen Attack Mine Camp in Pakistan",
        "body": "Five killed and 14 wounded in a militant attack on a "
                "mining project in Balochistan.",
        "source": "Associated Press",
        "scene": mini_mine,
    },
    {
        "kicker": "MIDDLE EAST",
        "headline": "Coalition Downs Missile Bound for Riyadh",
        "body": "A Saudi-led coalition downs a missile bound for Riyadh.",
        "source": "Associated Press",
        "scene": mini_missile,
    },
    {
        "kicker": "GAZA",
        "headline": "Gaza Flooding Raises Health Risks",
        "body": "Flooding increases health risks for families living in "
                "tents in Gaza.",
        "source": "Associated Press",
        "scene": mini_flood,
    },
    {
        "kicker": "CHINA",
        "headline": "26 Killed in Tunnel Fire in China",
        "body": "26 dead in a vehicle fire in a highway tunnel in East "
                "China — the world's deadliest road tunnel fire.",
        "source": "Agence France-Presse",
        "scene": mini_tunnel,
    },
]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 30
    cw = W - 2 * mx

    # --- Masthead ---
    title_f = font(SERIF_BOLD, 64)
    title = "THE SUNDAY BRIEF"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 26), title, font=title_f, fill=INK)
    d.line([(mx, 108), (W - mx, 108)], fill=RULE, width=4)
    d.line([(mx, 114), (W - mx, 114)], fill=RULE, width=1)
    date_f = font(SANS_BOLD, 24)
    tag_f = font(SANS, 22)
    d.text((mx, 124), DATE_LINE, font=date_f, fill=NAVY)
    tag = "WORLD NEWS  •  ONE PAGE  •  FIVE STORIES"
    d.text((W - mx - d.textlength(tag, font=tag_f), 126), tag,
           font=tag_f, fill=GREY)

    # --- Lead story ---
    y = 168
    kick_f = font(SANS_BOLD, 20)
    d.text((mx, y), "LEAD STORY  —  STRAIT OF HORMUZ", font=kick_f, fill=RED)
    y += 30
    head_f = font(SERIF_BOLD, 46)
    lines = wrap(d, "Fighter Jet Goes Down Over Hormuz", head_f, cw)
    y = draw_lines(d, lines, mx, y, head_f, INK, 54)
    y += 6
    deck_f = font(SANS, 24)
    deck = ("A fighter jet went down over the Strait of Hormuz. "
            "The pilot was rescued with help of a drone boat.")
    lines = wrap(d, deck, deck_f, cw)
    y = draw_lines(d, lines, mx, y, deck_f, (52, 52, 48), 31)
    y += 10
    scene_h = 190
    dusk_scene(d, mx, y, cw, scene_h)
    d.rectangle([mx, y, mx + cw, y + scene_h], outline=INK, width=2)
    y += scene_h + 10
    src_f = font(SANS_BOLD, 20)
    d.text((mx, y), "Source: Associated Press  •  6 December 2026",
           font=src_f, fill=NAVY)

    # --- Four smaller stories, 2 x 2 grid ---
    grid_y = 560
    card_w, card_h, gap = 472, 196, 12
    for i, card in enumerate(CARDS):
        cx = mx + (i % 2) * (card_w + gap)
        cy = grid_y + (i // 2) * (card_h + gap)
        d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=CARD_BG,
                    outline=INK, width=2)
        strip_h = 44
        card["scene"](d, cx + 2, cy + 2, card_w - 4, strip_h)
        d.line([(cx, cy + strip_h + 2), (cx + card_w, cy + strip_h + 2)],
               fill=INK, width=1)
        tx = cx + 14
        inner = card_w - 28
        yy = cy + strip_h + 10
        d.text((tx, yy), card["kicker"], font=font(SANS_BOLD, 16), fill=RED)
        yy += 21
        hf = font(SERIF_BOLD, 24)
        lines = wrap(d, card["headline"], hf, inner)
        yy = draw_lines(d, lines[:2], tx, yy, hf, INK, 28)
        yy += 2
        bf = font(SANS, 17)
        lines = wrap(d, card["body"], bf, inner)
        yy = draw_lines(d, lines[:2], tx, yy, bf, (52, 52, 48), 21)
        sf = font(SANS_BOLD, 16)
        d.text((tx, cy + card_h - 22),
               "Source: %s  •  6 December 2026" % card["source"],
               font=sf, fill=NAVY)

    # Footer rule and line.
    d.line([(mx, 978), (W - mx, 978)], fill=RULE, width=1)
    foot_f = font(SANS, 15)
    foot = "THE SUNDAY BRIEF  •  All stories reported on Sunday, 6 December 2026"
    d.text(((W - d.textlength(foot, font=foot_f)) / 2, 984), foot,
           font=foot_f, fill=GREY)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    img = build()
    img.save(path, format="PNG", optimize=True)
    os.chmod(path, 0o644)
    size = os.path.getsize(path)
    assert img.size[0] <= 1024 and img.size[1] <= 1024, "image too large"
    assert size <= MAX_BYTES, "image over 1 MiB: %d bytes" % size
    print("wrote %s (%dx%d, %d bytes)" % (path, img.size[0], img.size[1], size))


if __name__ == "__main__":
    main()
