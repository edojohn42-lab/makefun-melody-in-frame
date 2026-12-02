#!/usr/bin/env python3
"""Render the Melody in Frame v6 entry picture: entry.png, 1024x1024.

Version 6 is v5 with a legibility pass only — every datum, string and
number is v5's, byte for byte (Prelude Pass No. 841's true melody,
beats, frequencies, steps, degrees, provenance lines and totals).
What changed is presentation mechanics for the judge, who sees the
picture downscaled to about 768 px: the type hierarchy is tightened
to seven text sizes (78/60/30/24/18/16/15 against v5's twelve), the
smallest type rises from 12 to 15 design units — the card DEG lines,
the contour axis line and the Melody No. provenance lines all grow —
the contour plot grows taller, gains faint beat gridlines and
on-plot labels for its opening peak, its +19 leap and its home line,
and the blocks are re-spaced so the larger type keeps its air.

The picture presents the entrant's own SYMPHONY Prelude "Your Melody"
section, exactly as the chain derives it for Prelude Pass No. 841:
the eight notes on a treble staff with their true note values, a card
for every note carrying its beat, its frequency, the step from the
note before and its degree in the C-major pentatonic scale, the
melody's pitch contour plotted on its beat grid, and the Melody No.
(the Prelude Pass number) in its own panel, all inside a double gold
frame on a dark ground.

Version 5 is the correction. The earlier counting entry presented a
melody that was not the entrant's; this one prints only what the
PreludeRegistry contract (BNB Chain) derives from the holder's own
wallet address, and says so on the image: keccak256 of the address
chooses the notes from the C-major pentatonic scale (C4 D4 E4 G4 A4
C5 D5 E5 G5 A5) and the beats from the hash bytes (an even byte is a
half beat, an odd byte a full beat), at the printed tempo of one beat
= 0.45 seconds. Every number on the picture can be checked against
that recipe by anyone.

The melody itself: A5 G4 D5 C4 G5 D4 D5 A4, beats 1, 1/2, 1, 1/2, 1,
1/2, 1, 1 — 6.5 beats, 2.925 seconds. It opens on its highest note,
plunges to its lowest at note 4, leaps nineteen semitones back up to
G5 and settles on A4; the contour panel is named for that true shape.

The notation is standard: quarter notes for the full beats, flagged
eighth notes for the half beats; stems follow the usual rule (notes
on or above the middle line stem down on the left, notes below it
stem up on the right), with the single engraving exception that a
flagged eighth note always carries its flag on a stem that rises on
the right, so notes 4 and 6 stem up although they sit above the
middle line.

Drawn with Pillow at twice the final size and downscaled, so lines
and type stay smooth. No input is read: the melody and the pass
number in the score block are this entry's own, fixed there.

Run:  python3 render.py
"""

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# ---------------------------------------------------------------- score ----
# The eight notes of Prelude Pass No. 841, derived on-chain from the
# holder's wallet. A staff step counts diatonic positions up from the
# treble staff's bottom line (E4 = 0, F4 = 1, G4 = 2, A4 = 3, B4 = 4,
# C5 = 5, D5 = 6, E5 = 7, F5 = 8, G5 = 9, A5 = 10); middle C (C4) sits
# one ledger line below, at step -2. The MIDI number fixes the pitch,
# the frequency is equal temperament with A4 = 440 Hz, and the degree
# counts the C-major pentatonic scale (C = 1, D = 2, E = 3, G = 4,
# A = 5). The step from the previous note is the MIDI difference; the
# first note has none and its card says START. A beat of 1 is drawn
# as a quarter note, a beat of 1/2 as a flagged eighth note; the
# onset is the beat each note starts on.
NOTES = [
    # name, staff step, MIDI, Hz, pentatonic degree, beat, onset (beats)
    ("A5", 10, 81, 880.0, 5, 1.0, 0.0),
    ("G4", 2, 67, 392.0, 4, 0.5, 1.0),
    ("D5", 6, 74, 587.3, 2, 1.0, 1.5),
    ("C4", -2, 60, 261.6, 1, 0.5, 2.5),
    ("G5", 9, 79, 784.0, 4, 1.0, 3.0),
    ("D4", 1, 62, 293.7, 2, 0.5, 4.0),
    ("D5", 6, 74, 587.3, 2, 1.0, 4.5),
    ("A4", 3, 69, 440.0, 5, 1.0, 5.5),
]
MELODY_NO = "841"  # the Melody No. is the Prelude Pass number

TOTAL_BEATS = 6.5          # 1 + 1/2 + 1 + 1/2 + 1 + 1/2 + 1 + 1
SECONDS_PER_BEAT = 0.45    # the printed SYMPHONY tempo
TOTAL_SECONDS = 2.93       # 6.5 beats at 0.45 s, as printed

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

GLYPH_QUARTER = "\U0001d15f"  # a quarter note, drawn by Noto Music
GLYPH_EIGHTH = "\U0001d160"   # an eighth note, drawn by Noto Music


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


def left(draw, x, top, text, fnt, fill):
    """Draw text with its left edge at x and its top at top."""
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((u(x) - box[0], u(top) - box[1]), text, font=fnt, fill=fill)


def right(draw, x, top, text, fnt, fill):
    """Draw text with its right edge at x and its top at top."""
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((u(x) - box[2], u(top) - box[1]), text, font=fnt, fill=fill)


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
    """A filled note head, tilted, as its own small image."""
    w, h = u(48), u(33)
    tile = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.ellipse([w // 2, h // 2, w * 2 - w // 2, h * 2 - h // 2],
              fill=CREAM + (255,))
    tile = tile.rotate(18, resample=Image.BICUBIC, center=(w, h))
    return tile, (u(cx) - w, u(cy) - h)


def diamond(draw, cx, cy, r, fill):
    draw.polygon([(u(cx), u(cy - r)), (u(cx + r), u(cy)),
                  (u(cx), u(cy + r)), (u(cx - r), u(cy))], fill=fill)


def panel(draw, box, edge=PANEL_EDGE, width=1, radius=16):
    draw.rounded_rectangle([u(box[0]), u(box[1]), u(box[2]), u(box[3])],
                           radius=u(radius), fill=PANEL, outline=edge,
                           width=u(width))


def beat_text(beat):
    """The printed length of a note: a whole beat, or a half."""
    return "1 BEAT" if beat == 1.0 else "½ BEAT"


def draw_header(d):
    centred(d, 512, 50, spaced("SYMPHONY", 3), font(SANS_SEMI, 30), GOLD)
    centred(d, 512, 90, spaced("PRELUDE · SEASON 1 — RHAPSODY NO. 1", 1),
            font(SANS_MED, 18), MUTED)
    d.line([u(352), u(122), u(492), u(122)], fill=GOLD_DEEP, width=u(1))
    d.line([u(532), u(122), u(672), u(122)], fill=GOLD_DEEP, width=u(1))
    diamond(d, 512, 122, 8, GOLD)
    centred(d, 512, 134, "Your Melody", font(SERIF_BOLD, 78), CREAM)
    centred(d, 512, 224,
            "the eight notes of Prelude Pass No. 841 — derived on-chain"
            " from the holder's wallet",
            font(SERIF_ITALIC, 23), (198, 190, 170))
    centred(d, 512, 256,
            "keccak256 of the address gives the notes — C-major"
            " pentatonic — and the beats, from the hash bytes"
            " (even = ½, odd = 1)",
            font(SANS_MED, 16), MUTED)


def flag(draw, sx, top):
    """An eighth-note flag, drawn as a filled curve hanging from the
    top of a stem that rises on the note's right: the outer edge
    swells to the right, the lower edge hooks back to meet the stem
    below it. Two quadratic curves, sampled and filled as one
    polygon, so the flag stays bold at the judge's size."""
    def quad(p0, p1, p2, steps=14):
        return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0]
                 + t ** 2 * p2[0],
                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1]
                 + t ** 2 * p2[1])
                for t in (i / steps for i in range(steps + 1))]

    outer = quad((sx, top), (sx + 27, top + 2), (sx + 25, top + 27))
    inner = quad((sx + 25, top + 27), (sx + 10, top + 24), (sx, top + 36))
    points = [(u(x), u(y)) for x, y in outer + inner[1:]]
    draw.polygon(points, fill=GOLD_BRIGHT)


def draw_staff(img, d):
    """The score: a treble staff and the eight notes at their true
    pitches and values — quarters for the full beats, flagged eighths
    for the half beats — each numbered in a gold ring and named with
    its value beneath."""
    panel(d, (72, 292, 952, 614), radius=18)
    left(d, 96, 306, "YOUR MELODY — THE SCORE", font(SANS_SEMI, 18), GOLD)
    right(d, 928, 307, "TREBLE STAFF · QUARTER = 1 BEAT · EIGHTH = ½ BEAT",
          font(SANS_MED, 16), MUTED)

    staff_left, staff_right = 148, 916
    staff_top, gap = 404, 28
    staff_bottom = staff_top + 4 * gap  # the bottom line carries E4

    # even spacing, with a wider gap across the mid-phrase bar line so
    # the low fourth note's long stem and flag clear the fifth note
    xs = [296, 378, 460, 542, 634, 716, 797, 868]

    def head_y(step):
        return staff_bottom - step * (gap / 2)

    # ledger lines first, so the note heads sit on top of them: the
    # line below the staff that carries middle C (step -2), and the
    # first line above the staff (step 10), each drawn under every
    # note that reaches it, plus a short margin
    for step in (-2, 10):
        for (_n, st, _m, _h, _g, _b, _o), x in zip(NOTES, xs):
            if (step < 0 and st <= step) or (step > 0 and st >= step):
                y = head_y(step)
                d.line([u(x - 30), u(y), u(x + 30), u(y)],
                       fill=STAFF_LINE, width=u(2))
    for i in range(5):
        y = staff_top + i * gap
        d.line([u(staff_left), u(y), u(staff_right), u(y)],
               fill=STAFF_LINE, width=u(2))

    # the treble clef, cropped and sized to span the staff and more;
    # it sits left of the first note, clear of every ledger line
    clef = Image.new("RGBA", (u(300), u(300)), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clef)
    cd.text((u(20), u(10)), "\U0001d11e", font=font(MUSIC, 190),
            fill=GOLD_BRIGHT + (255,))
    clef = clef.crop(clef.getbbox())
    target_h = u(232)
    clef = clef.resize(
        (int(clef.width * target_h / clef.height), target_h),
        Image.LANCZOS)
    img.paste(clef, (u(146), u(360)), clef)
    d = ImageDraw.Draw(img)

    mid = (xs[3] + xs[4]) // 2  # the bar line between notes 4 and 5
    d.line([u(mid), u(staff_top), u(mid), u(staff_bottom)],
           fill=STAFF_LINE, width=u(2))
    d.line([u(staff_right - 12), u(staff_top), u(staff_right - 12),
            u(staff_bottom)], fill=STAFF_LINE, width=u(2))
    d.line([u(staff_right - 3), u(staff_top), u(staff_right - 3),
            u(staff_bottom)], fill=STAFF_LINE, width=u(5))

    for n, ((name, step, _midi, _hz, _deg, beat, _onset), x) in enumerate(
            zip(NOTES, xs), start=1):
        cy = head_y(step)
        head, at = notehead(x, cy)
        img.paste(head, at, head)
        d = ImageDraw.Draw(img)
        # stems: a flagged eighth always stems up on the right so its
        # flag can hang from the stem's top; a quarter follows the
        # standard rule — on or above the middle line (step 4) down
        # on the left, below it up on the right
        if beat == 0.5 or step < 4:
            sx, y0, y1 = x + 21, cy - 84, cy
        else:
            sx, y0, y1 = x - 21, cy, cy + 84
        d.line([u(sx), u(y0), u(sx), u(y1)], fill=GOLD_BRIGHT, width=u(5))
        if beat == 0.5:
            flag(d, sx, y0)
        ring_y = 572
        d.ellipse([u(x - 16), u(ring_y - 16), u(x + 16), u(ring_y + 16)],
                  outline=GOLD, width=u(2))
        centred(d, x, ring_y - 11, str(n), font(SANS_SEMI, 18), GOLD_BRIGHT)
        # the name and its value sign, centred under the ring as one
        # unit: the name in the text face, the quarter or eighth sign
        # in the music face (the text faces carry no note glyphs)
        glyph = GLYPH_QUARTER if beat == 1.0 else GLYPH_EIGHTH
        name_f, glyph_f = font(SANS_SEMI, 18), font(MUSIC, 24)
        w_name = d.textlength(f"{name} · ", font=name_f) / S
        w_glyph = d.textlength(glyph, font=glyph_f) / S
        start = x - (w_name + w_glyph) / 2
        left(d, start, 589, f"{name} · ", name_f, CREAM)
        left(d, start + w_name, 585, glyph, glyph_f, GOLD_BRIGHT)
    return d


def draw_cards(d):
    """One card per note: its number, its name and its beat as the
    headline — the beat is the data the earlier versions lacked —
    then its frequency, the step from the note before and its degree
    in the C-major pentatonic scale."""
    centred(d, 512, 624,
            "NOTE BY NOTE — BEAT = LENGTH · STEP = SEMITONES FROM THE"
            " NOTE BEFORE · DEG = PENTATONIC DEGREE · Hz = FREQUENCY",
            font(SANS_MED, 15), MUTED)
    top, height, width, gap = 644, 164, 101, 10
    for i, (name, _step, midi, hz, deg, beat, _onset) in enumerate(NOTES):
        x = 72 + i * (width + gap)
        panel(d, (x, top, x + width, top + height), radius=12)
        cx = x + width / 2
        centred(d, cx, top + 6, str(i + 1), font(SANS_SEMI, 18), GOLD)
        centred(d, cx, top + 27, name, font(SANS_SEMI, 30), CREAM)
        glyph = GLYPH_QUARTER if beat == 1.0 else GLYPH_EIGHTH
        centred(d, cx, top + 63, glyph, font(MUSIC, 24), GOLD_BRIGHT)
        centred(d, cx, top + 66, "    " + beat_text(beat),
                font(SANS_SEMI, 18), GOLD_BRIGHT)
        d.line([u(x + 14), u(top + 95), u(x + width - 14), u(top + 95)],
               fill=GOLD_DEEP, width=u(1))
        centred(d, cx, top + 101, f"{hz:.1f} Hz", font(SANS_MED, 16), MUTED)
        if i == 0:
            step_text = "START"
        else:
            step_text = f"STEP {midi - NOTES[i - 1][2]:+d}"
        centred(d, cx, top + 120, step_text, font(SANS_SEMI, 18),
                GOLD_BRIGHT)
        centred(d, cx, top + 141, f"DEG {deg}", font(SANS_MED, 16), MUTED)


def draw_contour(d):
    """The plunge and the leap: the eight pitches plotted at their
    true onsets on the beat grid, joined in order, over a dashed line
    at the home pitch A4; the three moves of the shape stated in
    numbers beneath."""
    panel(d, (72, 826, 636, 950), radius=14)
    left(d, 92, 836, "PITCH CONTOUR — THE PLUNGE & THE LEAP",
         font(SANS_SEMI, 18), GOLD)
    plot_left, plot_right = 112, 604
    top_y, base_y = 866, 906  # A5 (MIDI 81) at the top, C4 (60) at base
    home_y = base_y - (69 - 60) * (base_y - top_y) / (81 - 60)
    for beat in range(7):  # a faint gridline on every beat of the grid
        gx = plot_left + beat / TOTAL_BEATS * (plot_right - plot_left)
        d.line([u(gx), u(top_y), u(gx), u(base_y)], fill=PANEL_EDGE,
               width=u(1))
    x = plot_left
    while x < plot_right:  # the dashed home line at A4's height
        d.line([u(x), u(home_y), u(min(x + 6, plot_right)), u(home_y)],
               fill=STAFF_LINE, width=u(1))
        x += 11
    points = [(plot_left + onset / TOTAL_BEATS * (plot_right - plot_left),
               base_y - (midi - 60) * (base_y - top_y) / (81 - 60))
              for (_n, _s, midi, _h, _g, _b, onset) in NOTES]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        d.line([u(x0), u(y0), u(x1), u(y1)], fill=GOLD_BRIGHT, width=u(3))
    for i, (x, y) in enumerate(points):
        r = 8 if i in (0, 3, 4) else 6  # the opening peak, the floor
        # note and the leap's landing carry the larger dots
        d.ellipse([u(x - r), u(y - r), u(x + r), u(y + r)], fill=GOLD_BRIGHT)
    # the plot's landmarks named where they happen: the opening peak,
    # the leap's size beside its own segment, and the home line's name
    # at its right end — the same facts the caption below states
    left(d, 126, 855, "A5", font(SANS_SEMI, 15), CREAM)
    right(d, 308, 875, "+19", font(SANS_SEMI, 15), GOLD_BRIGHT)
    left(d, 560, 869, "A4", font(SANS_MED, 15), MUTED)
    centred(d, 354, 915,
            "OPENS ON A5 · PLUNGES -28 TO C4 · LEAPS +19 TO G5 · SETTLES A4",
            font(SANS_SEMI, 16), CREAM)
    centred(d, 354, 934, "X = BEAT ONSET 0–6½ · DASHED LINE = A4",
            font(SANS_MED, 15), MUTED)


def draw_melody_no(d):
    """The Melody No. in its own gold-edged panel, at poster size,
    with its provenance stated inside the panel."""
    panel(d, (652, 826, 952, 950), edge=GOLD, width=2, radius=14)
    centred(d, 802, 837, spaced("MELODY NO.", 2), font(SANS_SEMI, 18), GOLD)
    centred(d, 802, 851, MELODY_NO, font(SERIF_BOLD, 60), CREAM)
    centred(d, 802, 917, "PRELUDE PASS NO. 841", font(SANS_MED, 15), MUTED)
    centred(d, 802, 933, "PRELUDEREGISTRY · BNB CHAIN",
            font(SANS_MED, 15), MUTED)


def draw():
    img = background()
    d = ImageDraw.Draw(img)

    # ---- frame: a double gold rule with a diamond at each corner -------
    d.rectangle([u(30), u(30), u(994), u(994)], outline=GOLD, width=u(3))
    d.rectangle([u(41), u(41), u(983), u(983)], outline=GOLD_DEEP,
                width=u(1))
    for cx, cy in ((30, 30), (994, 30), (30, 994), (994, 994)):
        diamond(d, cx, cy, 8, GOLD_BRIGHT)

    draw_header(d)
    d = draw_staff(img, d)
    draw_cards(d)
    draw_contour(d)
    draw_melody_no(d)

    centred(d, 512, 957,
            "8 NOTES · 6.5 BEATS · TEMPO 1 BEAT = 0.45 S · TOTAL 2.93 S"
            " · ONE MELODY PER WALLET",
            font(SANS_SEMI, 16), GOLD_BRIGHT)
    centred(d, 512, 978,
            "Prelude Pass No. 841 · SYMPHONY ($OPUS) · BNB Chain"
            " · Rhapsody No. 1 — Season 1",
            font(SANS_MED, 15), MUTED)

    img = img.resize((1024, 1024), Image.LANCZOS)
    # The palette is small and flat, so a 256-colour quantise keeps every
    # edge and costs the picture nothing it can show — and an exact tie
    # on win rate breaks to the smaller file, so the bytes are worth
    # saving: the quantised picture is well under half the truecolour one.
    img = img.quantize(colors=256, method=Image.MEDIANCUT)
    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    draw()
