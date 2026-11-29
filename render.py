#!/usr/bin/env python3
"""Render the Melody in Frame entry picture: entry.png, 1024x1024, beside this file.

The picture is a framed presentation of the entrant's SYMPHONY Prelude
"Your Melody" section: the eight notes drawn on a treble staff, each note
numbered and named, the melody also spelled out in one line, and the
Melody No. (the Prelude Pass number) shown large beneath it.

Everything is drawn with Pillow at twice the final size and downscaled,
so lines and type stay smooth. No input is read: the melody and the pass
number below are this entry's own, fixed in the score block.

Run:  python3 render.py
"""

from PIL import Image, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- score ----
# The eight notes of the melody, as (name, staff step). A staff step counts
# diatonic positions up from the bottom line of the treble staff (E4 = 0):
# F4 = 1, G4 = 2, A4 = 3, B4 = 4, C5 = 5. The line rises to C5 and settles
# back to E4, an arch that reads at a glance.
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
S = 2                      # supersample factor; final picture is 1024x1024
W = 1024 * S


def u(v):
    """Design units (the 1024 grid) to device pixels."""
    return int(round(v * S))


# --------------------------------------------------------------- palette ---
INK_TOP = (13, 16, 23)
INK_BOTTOM = (18, 21, 29)
PANEL = (22, 27, 37)
PANEL_EDGE = (44, 51, 66)
GOLD = (201, 164, 92)
GOLD_BRIGHT = (230, 200, 122)
CREAM = (242, 234, 217)
MUTED = (154, 163, 178)
STAFF_LINE = (110, 118, 134)

FONTS = "/usr/share/fonts/truetype/noto/"


def font(name, size):
    return ImageFont.truetype(FONTS + name, u(size))


SERIF_BOLD = "NotoSerif-Bold.ttf"
SERIF_ITALIC = "NotoSerif-Italic.ttf"
SANS_SEMI = "NotoSans-SemiBold.ttf"
SANS_MED = "NotoSans-Medium.ttf"
MUSIC = "NotoMusic-Regular.ttf"


def spaced(text, tracking):
    """Letter-space a string with hair spaces between characters."""
    parts = []
    for ch in text:
        parts.append("\u200a" * (tracking + 1) if ch == " " else ch)
    return ("\u200a" * tracking).join(parts)


def centre(draw, cx, y, text, fnt, fill):
    """Draw text centred on cx with its top at y; return its height."""
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((u(cx) - (box[2] - box[0]) // 2 - box[0], u(y) - box[1]),
              text, font=fnt, fill=fill)
    return (box[3] - box[1]) / S


def background():
    """A quiet vertical gradient with a soft glow behind the title."""
    img = Image.new("RGB", (W, W))
    px = img.load()
    for row in range(W):
        t = row / W
        c = tuple(int(INK_TOP[i] + (INK_BOTTOM[i] - INK_TOP[i]) * t)
                  for i in range(3))
        for col in range(0, W, 8):
            for k in range(8):
                px[col + k, row] = c
    glow = Image.new("RGB", (W, W), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse([u(212), u(-260), u(812), u(340)], fill=(38, 30, 12))
    glow = glow.filter(ImageFilter.GaussianBlur(u(120)))
    from PIL import ImageChops
    return ImageChops.add(img, glow)


def notehead(cx, cy):
    """A filled quarter-note head, tilted, as its own small image."""
    w, h = u(36), u(25)
    head = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(head)
    d.ellipse([w // 2, h // 2, w * 2 - w // 2, h * 2 - h // 2],
              fill=CREAM + (255,))
    head = head.rotate(18, resample=Image.BICUBIC, center=(w, h))
    return head, (u(cx) - w, u(cy) - h)


def draw():
    img = background()
    d = ImageDraw.Draw(img)

    # ---- the frame: a double gold rule, the picture's gilt edge ----------
    d.rectangle([u(34), u(34), u(990), u(990)], outline=GOLD, width=u(3))
    d.rectangle([u(45), u(45), u(979), u(979)],
                outline=(122, 98, 55), width=u(1))

    # ---- header ----------------------------------------------------------
    centre(d, 512, 84, spaced("SYMPHONY", 3), font(SANS_SEMI, 30), GOLD)
    centre(d, 512, 126, spaced("PRELUDE · SEASON 1 — RHAPSODY NO. 1", 1),
           font(SANS_MED, 18), MUTED)
    # divider with a small diamond at its centre
    d.line([u(352), u(172), u(492), u(172)], fill=(122, 98, 55), width=u(1))
    d.line([u(532), u(172), u(672), u(172)], fill=(122, 98, 55), width=u(1))
    d.polygon([(u(512), u(163)), (u(521), u(172)), (u(512), u(181)),
               (u(503), u(172))], fill=GOLD)

    # ---- title -----------------------------------------------------------
    centre(d, 512, 196, "Your Melody", font(SERIF_BOLD, 92), CREAM)
    centre(d, 512, 306, "the eight notes of your Prelude Pass",
           font(SERIF_ITALIC, 29), (196, 188, 168))

    # ---- the staff panel ---------------------------------------------------
    d.rounded_rectangle([u(84), u(356), u(940), u(676)], radius=u(18),
                        fill=PANEL, outline=PANEL_EDGE, width=u(1))
    staff_top, gap = 448, 26            # top line y, distance between lines
    staff_bottom = staff_top + 4 * gap  # bottom line = E4
    left, right = 128, 896
    for i in range(5):
        y = staff_top + i * gap
        d.line([u(left), u(y), u(right), u(y)], fill=STAFF_LINE, width=u(2))
    # treble clef: render it alone, crop to the glyph, and set it so it
    # spans the staff and a little beyond, the way a printed clef does
    clef_img = Image.new("RGBA", (u(300), u(300)), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clef_img)
    cd.text((u(20), u(10)), "\U0001d11e", font=font(MUSIC, 190),
            fill=GOLD_BRIGHT + (255,))
    clef_img = clef_img.crop(clef_img.getbbox())
    target_h = u(196)
    clef_img = clef_img.resize(
        (int(clef_img.width * target_h / clef_img.height), target_h),
        Image.LANCZOS)
    img.paste(clef_img, (u(146), u(404)), clef_img)
    d = ImageDraw.Draw(img)
    # mid bar line and the final double bar
    mid = (542 + 622) // 2
    d.line([u(mid), u(staff_top), u(mid), u(staff_bottom)],
           fill=STAFF_LINE, width=u(2))
    d.line([u(right - 12), u(staff_top), u(right - 12), u(staff_bottom)],
           fill=STAFF_LINE, width=u(2))
    d.line([u(right - 4), u(staff_top), u(right - 4), u(staff_bottom)],
           fill=STAFF_LINE, width=u(5))

    # the eight notes, numbered and named beneath the staff
    xs = [300 + round(i * (864 - 300) / 7) for i in range(8)]
    for n, ((name, step), x) in enumerate(zip(MELODY, xs), start=1):
        cy = staff_bottom - step * (gap / 2)
        head, at = notehead(x, cy)
        img.paste(head, at, head)
        d = ImageDraw.Draw(img)
        # stem: up on the right below the middle line, down on the left at it
        if step >= 4:
            sx, y0, y1 = x - 16, cy, cy + 76
        else:
            sx, y0, y1 = x + 16, cy - 76, cy
        d.line([u(sx), u(y0), u(sx), u(y1)], fill=GOLD_BRIGHT, width=u(4))
        # number in a small gold ring, note name beneath
        ring_y = 592
        d.ellipse([u(x - 15), u(ring_y - 15), u(x + 15), u(ring_y + 15)],
                  outline=GOLD, width=u(2))
        centre(d, x, ring_y - 11, str(n), font(SANS_SEMI, 20), GOLD_BRIGHT)
        centre(d, x, 628, name, font(SANS_SEMI, 24), CREAM)

    # ---- the melody in one line -------------------------------------------
    names = "  ·  ".join(name for name, _ in MELODY)
    centre(d, 512, 706, names, font(SANS_SEMI, 33), CREAM)

    # ---- the Melody No. ------------------------------------------------------
    centre(d, 512, 772, spaced("MELODY NO.", 2), font(SANS_SEMI, 24), GOLD)
    centre(d, 512, 800, MELODY_NO, font(SERIF_BOLD, 118), CREAM)
    centre(d, 512, 934,
           "Prelude Pass · SYMPHONY ($OPUS) · BNB Chain",
           font(SANS_MED, 19), MUTED)

    img = img.resize((1024, 1024), Image.LANCZOS)
    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    draw()
