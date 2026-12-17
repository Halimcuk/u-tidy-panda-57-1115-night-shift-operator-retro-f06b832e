#!/usr/bin/env python3
"""Night Shift Operator: retro-futuristic mission patch.

Draws one 1024x1024 PNG: a mechanical owl operator (twin moon eyes,
antenna beacon, chest battery gauge) inside an orange mission-patch ring
lettered NIGHT SHIFT / OPERATOR, with its 23:00 - 07:00 shift pill.
Flat mid-century screen-print palette, bold silhouettes, readable at
sleeve-patch size. Rendered at 2x and downscaled for crisp edges.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample factor; design space is 1024x1024
W = 1024 * S

NAVY = (7, 20, 43)
SKY = (11, 29, 58)
CREAM = (255, 243, 214)
ORANGE = (255, 122, 26)
RED = (230, 59, 46)
TEAL = (14, 95, 99)
TEAL_LT = (21, 154, 140)
YELLOW = (255, 197, 61)
INK = (10, 18, 38)


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size * S)
    return ImageFont.load_default(size=size * S)


def box(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return [(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def diamond(d, cx, cy, r, fill):
    d.polygon(pts([(cx, cy - r), (cx + r * 0.62, cy), (cx, cy + r),
                   (cx - r * 0.62, cy)]), fill=fill)


def arc_text(img, text, radius, center_deg, spread_deg, size, fill, flip):
    """Letters along a circle. flip=False: top arc; flip=True: bottom arc."""
    f = font(size)
    n = len(text)
    for i, ch in enumerate(text):
        t = 0.5 if n == 1 else i / (n - 1)
        if flip:
            deg = center_deg + spread_deg / 2 - t * spread_deg
            rot = -(deg - 90)
        else:
            deg = center_deg - spread_deg / 2 + t * spread_deg
            rot = -(deg + 90)
        if ch == " ":
            continue
        tile = Image.new("RGBA", (size * 2 * S, size * 2 * S), (0, 0, 0, 0))
        td = ImageDraw.Draw(tile)
        td.text((size * S, size * S), ch, font=f, fill=fill + (255,),
                anchor="mm")
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        a = math.radians(deg)
        x = (512 + radius * math.cos(a)) * S
        y = (512 + radius * math.sin(a)) * S
        img.alpha_composite(tile, (int(x - size * S), int(y - size * S)))


def main():
    img = Image.new("RGBA", (W, W), NAVY + (255,))
    d = ImageDraw.Draw(img)

    # corner halftone dots, screen-print flavour
    for gx in range(28, 1024, 56):
        for gy in range(28, 1024, 56):
            if math.hypot(gx - 512, gy - 512) > 520:
                d.ellipse(box(gx, gy, 5), fill=(24, 48, 84))

    # patch body: orange ring on navy ground
    d.ellipse(box(512, 512, 496), fill=ORANGE, outline=INK, width=6 * S)
    # stitch dashes near the rim
    for a in range(0, 360, 5):
        d.arc(box(512, 512, 478), start=a, end=a + 2.6,
              fill=CREAM, width=5 * S)
    # inner sky disc
    d.ellipse(box(512, 512, 384), fill=SKY, outline=CREAM, width=6 * S)

    # stars inside the sky
    for cx, cy, r in [(250, 300, 13), (790, 270, 15), (820, 470, 11),
                      (215, 520, 11), (300, 700, 10), (745, 690, 12),
                      (655, 205, 10), (380, 185, 9)]:
        diamond(d, cx, cy, r, CREAM)
    for cx, cy in [(700, 380), (270, 620), (770, 600), (330, 250)]:
        d.ellipse(box(cx, cy, 5), fill=YELLOW)

    # crescent moon behind the owl, upper left
    d.ellipse(box(330, 320, 98), fill=CREAM)
    d.ellipse(box(372, 292, 88), fill=SKY)

    # tilted orbit ring, clipped to the sky disc
    orbit = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse(box(512, 530, 435, 148), outline=ORANGE + (255,),
               width=15 * S)
    orbit = orbit.rotate(16, resample=Image.BICUBIC, center=(512 * S, 530 * S))
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).ellipse(box(512, 512, 380), fill=255)
    img.paste(orbit, (0, 0), Image.composite(
        orbit.split()[3], Image.new("L", (W, W), 0), mask))
    d = ImageDraw.Draw(img)

    # ---- the owl operator ----
    # antenna + beacon
    d.line(pts([(512, 262), (512, 188)]), fill=CREAM, width=10 * S)
    for dx, dy in [(-38, -26), (38, -26), (-46, 8), (46, 8)]:
        d.line(pts([(512 + dx * 0.55, 168 + dy * 0.55),
                    (512 + dx, 168 + dy)]), fill=YELLOW, width=7 * S)
    d.ellipse(box(512, 168, 24), fill=RED, outline=CREAM, width=6 * S)
    d.ellipse(box(503, 159, 7), fill=CREAM)

    # body silhouette: geometric owl with ear tufts
    body = [(340, 198), (430, 272), (512, 248), (594, 272), (684, 198),
            (668, 338), (692, 478), (656, 652), (582, 762), (512, 788),
            (442, 762), (368, 652), (332, 478), (356, 338)]
    d.polygon(pts(body), fill=TEAL)
    d.line(pts(body + [body[0]]), fill=CREAM, width=11 * S, joint="curve")
    # inner ear triangles
    d.polygon(pts([(386, 244), (432, 292), (398, 318)]), fill=ORANGE)
    d.polygon(pts([(638, 244), (592, 292), (626, 318)]), fill=ORANGE)

    # wings with feather arcs
    for sign in (-1, 1):
        wing = [(512 + sign * 150, 486), (512 + sign * 92, 548),
                (512 + sign * 96, 706), (512 + sign * 156, 638)]
        d.polygon(pts(wing), fill=(9, 64, 82))
        d.line(pts(wing + [wing[0]]), fill=CREAM, width=7 * S, joint="curve")
        for k in range(3):
            y0 = 545 + k * 48
            d.arc(box(512 + sign * 112, y0, 30, 34),
                  start=20 if sign < 0 else 110,
                  end=160 if sign < 0 else 250,
                  fill=TEAL_LT, width=7 * S)

    # belly plate
    d.ellipse(box(512, 652, 96, 118), fill=CREAM, outline=INK, width=6 * S)

    # twin moon eyes: cream disc, orange iris, navy pupil, highlight
    for ex in (443, 581):
        d.ellipse(box(ex, 408, 80), fill=CREAM, outline=INK, width=7 * S)
        d.ellipse(box(ex, 408, 50), fill=ORANGE)
        d.ellipse(box(ex, 408, 27), fill=INK)
        d.ellipse(box(ex - 16, 390, 11), fill=CREAM)
    # brow chevrons
    d.line(pts([(382, 322), (443, 300), (498, 326)]), fill=CREAM,
           width=11 * S, joint="curve")
    d.line(pts([(526, 326), (581, 300), (642, 322)]), fill=CREAM,
           width=11 * S, joint="curve")
    # beak diamond
    d.polygon(pts([(512, 462), (544, 496), (512, 540), (480, 496)]),
              fill=ORANGE, outline=INK, width=6 * S)

    # chest battery gauge
    d.pieslice(box(512, 648, 60), start=180, end=360, fill=SKY,
               outline=INK, width=6 * S)
    d.rectangle([452 * S, 646 * S, 572 * S, 652 * S], fill=SKY)
    for ang in (180, 225, 270, 315, 360):
        a = math.radians(ang)
        d.line(pts([(512 + 44 * math.cos(a), 648 + 44 * math.sin(a)),
                    (512 + 56 * math.cos(a), 648 + 56 * math.sin(a))]),
               fill=CREAM, width=6 * S)
    a = math.radians(318)
    d.line(pts([(512, 648), (512 + 48 * math.cos(a),
                              648 + 48 * math.sin(a))]),
           fill=ORANGE, width=9 * S)
    d.ellipse(box(512, 648, 11), fill=RED, outline=INK, width=4 * S)
    # battery bars under the gauge
    for i, col in enumerate((TEAL_LT, TEAL_LT, YELLOW, ORANGE)):
        x0 = 452 + i * 32
        d.rounded_rectangle([x0 * S, 690 * S, (x0 + 24) * S, 718 * S],
                            radius=6 * S, fill=col, outline=INK, width=4 * S)

    # console bar the owl grips, with indicator lights
    d.rounded_rectangle([326 * S, 788 * S, 698 * S, 824 * S],
                        radius=18 * S, fill=ORANGE, outline=INK, width=6 * S)
    for lx, col in [(386, TEAL_LT), (512, YELLOW), (638, RED)]:
        d.ellipse(box(lx, 806, 13), fill=col, outline=INK, width=5 * S)
    # feet: three toes each side over the bar
    for fx in (452, 572):
        for off in (-24, 0, 24):
            d.line(pts([(fx + off * 0.4, 776), (fx + off, 812)]),
                   fill=CREAM, width=11 * S)
            d.ellipse(box(fx + off, 814, 8), fill=CREAM)

    # satellite riding the orbit, upper right
    sx, sy = 772, 348
    d.rectangle([(sx - 66) * S, (sy - 16) * S, (sx - 24) * S, (sy + 16) * S],
                fill=TEAL_LT, outline=CREAM, width=5 * S)
    d.rectangle([(sx + 24) * S, (sy - 16) * S, (sx + 66) * S, (sy + 16) * S],
                fill=TEAL_LT, outline=CREAM, width=5 * S)
    d.ellipse(box(sx, sy, 26), fill=CREAM, outline=INK, width=5 * S)
    d.ellipse(box(sx, sy, 11), fill=RED)

    # ring lettering + side stars
    arc_text(img, "NIGHT SHIFT", 434, -90, 118, 62, INK, flip=False)
    arc_text(img, "OPERATOR", 434, 90, 92, 62, INK, flip=True)
    d = ImageDraw.Draw(img)
    diamond(d, 78, 512, 24, INK)
    diamond(d, 946, 512, 24, INK)

    # shift-hours pill inside the sky
    d.rounded_rectangle([380 * S, 836 * S, 644 * S, 888 * S],
                        radius=26 * S, fill=CREAM, outline=INK, width=6 * S)
    d.text((512 * S, 863 * S), "23:00 - 07:00", font=font(31),
           fill=INK, anchor="mm")

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    dest = resolve_output_dir()
    out.save(os.path.join(dest, "entry.png"), optimize=True)


def resolve_output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output"
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(local, exist_ok=True)
    return local


if __name__ == "__main__":
    main()
