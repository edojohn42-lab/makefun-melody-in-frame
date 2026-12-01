#!/usr/bin/env python3
"""Render the Melody in Frame v2 entry picture: entry.png, 1024x1024.

The picture presents the entrant's SYMPHONY Prelude "Your Melody" section:
the eight notes on a treble staff inside a panel, each note carrying its
number in a gold ring and its name beneath, the melody spelled once more
in a single line, and the Melody No. (the Prelude Pass number) set very
large under it, all inside a double gold frame on a dark ground.

Version 2 keeps the first version's identity and answers what the first
judged round showed: everything the judge must read is larger. The staff
is taller, the noteheads bigger, the names under the notes a size up, the
one-line melody a size up, and the Melody No. much larger, with the dead
space between sections taken out so the frame reads full and balanced.

Drawn with Pillow at twice the final size and downscaled, so lines and
type stay smooth. No input is read: the melody and the pass number in the
score block are this entry's own, fixed there.

Run:  python3 render.py
"""

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- score ----
# The eight notes as (name, staff step). A step counts diatonic positions
# up from the treble staff's bottom line: E4 = 0, F4 = 1, G4 = 2, A4 = 3,
# B4 = 4, C5 = 5. The line rises E4 to C5 and settles back to E4.
MELODY = [
    ("E4", 0),
    ("G4", 2),
    ("A4", 3),
    ("C5", 5),
    ("B4", 4),
    ("A4", 3),
    ("G4", 2),
    ("E4", 0),
]
MELODY_NO = "742"  # the Melody No. is the Prelude Pass number

# ------------------------------------------------------------- geometry ----
S = 2  # supersample factor; the finished picture is 1024x1024
W = 1024 * S


def u(v):
    """Design units (the 1024 grid) to device pixels."""
    return int(round(v * S))


# --------------------------------------------------------------- palette ---
INK_TOP = (13, 16, 23)
INK_BOTTOM = (19, 22, 30)
PANEL = (22, 27, 37)
PANEL_EDGE = (46, 53, 68)
GOLD = (201, 164, 92)
GOLD_DEEP = (122, 98, 55)
GOLD_BRIGHT = (232, 202, 124)
CREAM = (243, 235, 218)
MUTED = (156, 165, 180)
STAFF_LINE = (116, 124, 140)

FONT_DIR = "/usr/share/fonts/truetype/noto/"
SERIF_BOLD = "NotoSerif-Bold.ttf"
SERIF_ITALIC = "NotoSerif-Italic.ttf"
SANS_SEMI = "NotoSans-SemiBold.ttf"
SANS_MED = "NotoSans-Medium.ttf"
MUSIC = "NotoMusic-Regular.ttf"


def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, u(size))


def spaced(text, tracking):
    """Letter-space a string with hair spaces between its characters."""
    hair = " "
    return (hair * tracking).join(
        hair * (tracking + 1) if ch == " " else ch for ch in text)


def centred(draw, cx, top, text, fnt, fill):
    """Draw text centred on cx with its top at top; return its height."""
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((u(cx) - (box[2] - box[0]) // 2 - box[0], u(top) - box[1]),
              text, font=fnt, fill=fill)
    return (box[3] - box[1]) / S


def background():
    """A quiet vertical gradient with a soft glow behind the header."""
    column = Image.new("RGB", (1, W))
    px = column.load()
    for row in range(W):
        t = row / (W - 1)
        px[0, row] = tuple(
            int(INK_TOP[i] + (INK_BOTTOM[i] - INK_TOP[i]) * t)
            for i in range(3))
    img = column.resize((W, W))
    glow = Image.new("RGB", (W, W), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([u(202), u(-270), u(822), u(350)], fill=(40, 31, 12))
    glow = glow.filter(ImageFilter.GaussianBlur(u(120)))
    return ImageChops.add(img, glow)


def notehead(cx, cy):
    """A filled quarter-note head, tilted, as its own small image."""
    w, h = u(46), u(32)
    tile = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.ellipse([w // 2, h // 2, w * 2 - w // 2, h * 2 - h // 2],
              fill=CREAM + (255,))
    tile = tile.rotate(18, resample=Image.BICUBIC, center=(w, h))
    return tile, (u(cx) - w, u(cy) - h)


def diamond(draw, cx, cy, r, fill):
    draw.polygon([(u(cx), u(cy - r)), (u(cx + r), u(cy)),
                  (u(cx), u(cy + r)), (u(cx - r), u(cy))], fill=fill)


def draw():
    img = background()
    d = ImageDraw.Draw(img)

    # ---- frame: a double gold rule with a diamond at each corner -------
    d.rectangle([u(34), u(34), u(990), u(990)], outline=GOLD, width=u(3))
    d.rectangle([u(45), u(45), u(979), u(979)], outline=GOLD_DEEP,
                width=u(1))
    for cx, cy in ((34, 34), (990, 34), (34, 990), (990, 990)):
        diamond(d, cx, cy, 8, GOLD_BRIGHT)

    # ---- header ---------------------------------------------------------
    centred(d, 512, 78, spaced("SYMPHONY", 3), font(SANS_SEMI, 31), GOLD)
    centred(d, 512, 120, spaced("PRELUDE · SEASON 1 — RHAPSODY NO. 1", 1),
            font(SANS_MED, 18), MUTED)
    d.line([u(352), u(164), u(492), u(164)], fill=GOLD_DEEP, width=u(1))
    d.line([u(532), u(164), u(672), u(164)], fill=GOLD_DEEP, width=u(1))
    diamond(d, 512, 164, 9, GOLD)

    # ---- title ----------------------------------------------------------
    centred(d, 512, 190, "Your Melody", font(SERIF_BOLD, 96), CREAM)
    centred(d, 512, 302, "the eight notes of your Prelude Pass",
            font(SERIF_ITALIC, 29), (198, 190, 170))

    # ---- the staff panel --------------------------------------------------
    d.rounded_rectangle([u(84), u(348), u(940), u(696)], radius=u(18),
                        fill=PANEL, outline=PANEL_EDGE, width=u(1))
    staff_top, gap = 428, 32  # top line, distance between the lines
    staff_bottom = staff_top + 4 * gap  # the bottom line carries E4
    left, right = 124, 900
    for i in range(5):
        y = staff_top + i * gap
        d.line([u(left), u(y), u(right), u(y)], fill=STAFF_LINE, width=u(2))
    # the treble clef, set alone, cropped, and sized to span the staff
    clef = Image.new("RGBA", (u(300), u(300)), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clef)
    cd.text((u(20), u(10)), "\U0001d11e", font=font(MUSIC, 190),
            fill=GOLD_BRIGHT + (255,))
    clef = clef.crop(clef.getbbox())
    target_h = u(232)
    clef = clef.resize(
        (int(clef.width * target_h / clef.height), target_h),
        Image.LANCZOS)
    img.paste(clef, (u(140), u(392)), clef)
    d = ImageDraw.Draw(img)
    # the mid bar line and the closing double bar
    xs = [296 + round(i * (872 - 296) / 7) for i in range(8)]
    mid = (xs[3] + xs[4]) // 2
    d.line([u(mid), u(staff_top), u(mid), u(staff_bottom)],
           fill=STAFF_LINE, width=u(2))
    d.line([u(right - 13), u(staff_top), u(right - 13), u(staff_bottom)],
           fill=STAFF_LINE, width=u(2))
    d.line([u(right - 4), u(staff_top), u(right - 4), u(staff_bottom)],
           fill=STAFF_LINE, width=u(5))

    # the eight notes: head and stem on the staff, then below it the
    # number in its gold ring and the note's name, both a size up in v2
    for n, ((name, step), x) in enumerate(zip(MELODY, xs), start=1):
        cy = staff_bottom - step * (gap / 2)
        head, at = notehead(x, cy)
        img.paste(head, at, head)
        d = ImageDraw.Draw(img)
        if step >= 4:  # stem down, on the head's left
            sx, y0, y1 = x - 20, cy, cy + 96
        else:  # stem up, on the head's right
            sx, y0, y1 = x + 20, cy - 96, cy
        d.line([u(sx), u(y0), u(sx), u(y1)], fill=GOLD_BRIGHT, width=u(5))
        ring_y = 622
        d.ellipse([u(x - 19), u(ring_y - 19), u(x + 19), u(ring_y + 19)],
                  outline=GOLD, width=u(2))
        centred(d, x, ring_y - 13, str(n), font(SANS_SEMI, 24), GOLD_BRIGHT)
        centred(d, x, 652, name, font(SANS_SEMI, 28), CREAM)

    # ---- the melody in one line -----------------------------------------
    names = "  ·  ".join(name for name, _ in MELODY)
    centred(d, 512, 724, names, font(SANS_SEMI, 38), CREAM)

    # ---- the Melody No., set much larger in v2 ----------------------------
    centred(d, 512, 782, spaced("MELODY NO.", 2), font(SANS_SEMI, 25),
            GOLD)
    centred(d, 512, 808, MELODY_NO, font(SERIF_BOLD, 146), CREAM)
    centred(d, 512, 954,
            "Prelude Pass No. 742 · SYMPHONY ($OPUS) · BNB Chain",
            font(SANS_MED, 18), MUTED)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    draw()
