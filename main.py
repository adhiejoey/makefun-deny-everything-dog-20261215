#!/usr/bin/env python3
"""I Saw Nothing -- signed-distance cartoon, pure stdlib.

Scene is a list of shapes; each shape is a signed-distance function
painted only inside its bounding box. Negative distance = inside.
A thin dark band just outside each silhouette gives the ink outline.
Output: entry.png (1024x1024) in $MAKEFUN_OUTPUT_DIR.
"""
import math
import os
import struct
import zlib

SIZE = 1024
canvas = bytearray(SIZE * SIZE * 3)

# palette: warm wall, teal sofa, golden dog, white evidence
WALL = (246, 236, 218)
FLOOR = (203, 164, 116)
RUG = (178, 84, 70)
RUG_IN = (196, 108, 88)
SOFA = (58, 112, 124)
SOFA_DARK = (42, 88, 100)
SOFA_LITE = (84, 140, 150)
FLUFF = (253, 251, 246)
FLUFF_SH = (228, 224, 212)
GOLD = (226, 168, 76)
GOLD_DARK = (196, 134, 52)
CREAM = (250, 230, 188)
INK = (40, 36, 32)
NOSE = (34, 30, 30)
TONGUE = (236, 138, 148)
COLLAR = (198, 62, 62)
TAG = (242, 202, 92)
FRAME = (120, 84, 52)
ART = (168, 198, 214)


def sd_circle(x, y, cx, cy, r):
    return math.hypot(x - cx, y - cy) - r


def sd_ellipse(x, y, cx, cy, rx, ry):
    # scaled-space approximation, good enough for flat cartoon shapes
    qx, qy = (x - cx) / rx, (y - cy) / ry
    return (math.hypot(qx, qy) - 1.0) * min(rx, ry)


def sd_rbox(x, y, cx, cy, hw, hh, rad):
    qx = abs(x - cx) - (hw - rad)
    qy = abs(y - cy) - (hh - rad)
    ax, ay = max(qx, 0.0), max(qy, 0.0)
    return math.hypot(ax, ay) + min(max(qx, qy), 0.0) - rad


def sd_segment(x, y, ax, ay, bx, by, width):
    vx, vy = bx - ax, by - ay
    t = ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)
    t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
    return math.hypot(x - (ax + t * vx), y - (ay + t * vy)) - width


def paint(sdf, bbox, color, outline=0.0):
    """Fill where sdf<=0 inside bbox; optional ink band outside edge."""
    x0, y0, x1, y1 = (max(0, int(bbox[0])), max(0, int(bbox[1])),
                      min(SIZE, int(bbox[2]) + 1),
                      min(SIZE, int(bbox[3]) + 1))
    for y in range(y0, y1):
        row = y * SIZE * 3
        for x in range(x0, x1):
            d = sdf(x, y)
            if d <= 0:
                i = row + x * 3
                canvas[i:i + 3] = bytes(color)
            elif outline and d <= outline:
                i = row + x * 3
                canvas[i:i + 3] = bytes(INK)


def disc(cx, cy, r, color, outline=0.0):
    paint(lambda x, y: sd_circle(x, y, cx, cy, r),
          (cx - r - 6, cy - r - 6, cx + r + 6, cy + r + 6), color, outline)


def blob(cx, cy, rx, ry, color, outline=0.0):
    paint(lambda x, y: sd_ellipse(x, y, cx, cy, rx, ry),
          (cx - rx - 6, cy - ry - 6, cx + rx + 6, cy + ry + 6),
          color, outline)


def box(cx, cy, hw, hh, rad, color, outline=0.0):
    paint(lambda x, y: sd_rbox(x, y, cx, cy, hw, hh, rad),
          (cx - hw - 6, cy - hh - 6, cx + hw + 6, cy + hh + 6),
          color, outline)


def limb(ax, ay, bx, by, width, color, outline=0.0):
    paint(lambda x, y: sd_segment(x, y, ax, ay, bx, by, width),
          (min(ax, bx) - width - 6, min(ay, by) - width - 6,
           max(ax, bx) + width + 6, max(ay, by) + width + 6),
          color, outline)


def room():
    box(512, 380, 512, 380, 0, WALL)
    box(512, 892, 512, 132, 0, FLOOR)
    for i in range(5):  # floorboards
        limb(0, 800 + i * 48, SIZE, 800 + i * 48, 2, (182, 142, 96))
    blob(512, 918, 400, 74, RUG)
    blob(512, 918, 336, 54, RUG_IN)
    # crooked picture frame: the room itself is shocked
    paint(lambda x, y: sd_rbox(
              (x - 238) * 0.985 + (y - 214) * 0.174,
              -(x - 238) * 0.174 + (y - 214) * 0.985, 0, 0, 118, 92, 6),
          (100, 96, 376, 332), FRAME, outline=3)
    paint(lambda x, y: sd_rbox(
              (x - 238) * 0.985 + (y - 214) * 0.174,
              -(x - 238) * 0.174 + (y - 214) * 0.985, 0, 0, 100, 74, 4),
          (118, 114, 358, 314), ART)
    disc(206, 188, 30, TAG)                 # sun in the painting
    blob(252, 252, 74, 24, (122, 172, 112))  # its hill


def sofa():
    box(512, 540, 348, 170, 46, SOFA, outline=4)        # backrest
    box(512, 452, 348, 62, 40, SOFA_LITE)               # top light
    box(196, 650, 74, 150, 40, SOFA_DARK, outline=4)    # arms
    box(828, 650, 74, 150, 40, SOFA_DARK, outline=4)
    blob(196, 512, 76, 38, SOFA)
    blob(828, 512, 76, 38, SOFA)
    box(512, 742, 330, 84, 30, SOFA_DARK, outline=4)    # seat base
    box(330, 652, 128, 74, 26, SOFA_LITE, outline=3)    # left cushion
    box(694, 652, 128, 74, 26, SOFA_LITE, outline=3)    # right cushion
    # the burst middle cushion: dark crater where the stuffing escaped
    blob(512, 656, 118, 62, (34, 62, 72), outline=3)
    for ang in range(0, 360, 24):  # torn fabric teeth around the crater
        t = math.radians(ang)
        limb(512 + 104 * math.cos(t), 656 + 52 * math.sin(t),
             512 + 132 * math.cos(t), 656 + 70 * math.sin(t),
             7, SOFA_LITE)
    box(262, 846, 20, 30, 6, INK)   # legs
    box(762, 846, 20, 30, 6, INK)


def fluff_puff(cx, cy, r):
    disc(cx, cy + r // 4, r, FLUFF_SH)
    disc(cx, cy, r, FLUFF)
    disc(cx - r // 2, cy - r // 4, max(7, r * 2 // 3), FLUFF)
    disc(cx + r // 2, cy - r // 5, max(6, r // 2), FLUFF)


def explosion():
    # two sofa springs boinged out of the backrest, still wobbling
    for sx, lean in ((300, -26), (724, 26)):
        pts = [(sx + lean * i // 4 + (16 if i % 2 else -16),
                470 - i * 26) for i in range(5)]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            limb(ax, ay, bx, by, 6, (150, 152, 158))
        fluff_puff(pts[-1][0], pts[-1][1] - 18, 20)
    # stuffing everywhere: sofa, floor, mid-air -- the crime scene
    puffs = [(512, 600, 44), (408, 636, 32), (622, 630, 34),
             (318, 560, 26), (712, 552, 28), (452, 486, 24),
             (584, 478, 22), (268, 668, 26), (762, 672, 26),
             (372, 806, 34), (664, 812, 32), (512, 856, 38),
             (196, 838, 28), (836, 846, 30), (128, 918, 32),
             (902, 924, 34), (420, 934, 28), (616, 940, 26),
             (512, 372, 18), (338, 404, 16), (694, 398, 16),
             (176, 452, 18), (856, 458, 18), (512, 772, 24),
             (262, 300, 14), (768, 282, 14), (640, 208, 12)]
    for cx, cy, r in puffs:
        fluff_puff(cx, cy, r)


def dog():
    # tail thumping innocently at the side, fluff stuck to its tip
    limb(628, 756, 772, 640, 30, GOLD_DARK, outline=3)
    fluff_puff(786, 626, 24)
    # haunches + body, sitting square in front of the crater
    blob(398, 742, 62, 78, GOLD_DARK, outline=3)
    blob(626, 742, 62, 78, GOLD_DARK, outline=3)
    blob(512, 648, 124, 142, GOLD, outline=4)
    blob(512, 690, 84, 100, CREAM)
    # straight front legs, paws together: the picture of innocence
    limb(466, 716, 466, 838, 27, GOLD, outline=3)
    limb(558, 716, 558, 838, 27, GOLD, outline=3)
    blob(466, 852, 40, 20, GOLD_DARK, outline=3)
    blob(558, 852, 40, 20, GOLD_DARK, outline=3)
    for tx in (448, 466, 484, 540, 558, 576):  # toe lines
        limb(tx, 840, tx, 864, 2, INK)
    # ears, head, muzzle
    blob(402, 452, 46, 104, GOLD_DARK, outline=3)
    blob(622, 452, 46, 104, GOLD_DARK, outline=3)
    disc(512, 440, 116, GOLD, outline=4)
    blob(512, 502, 66, 50, CREAM)
    blob(512, 476, 28, 19, NOSE)
    disc(502, 469, 7, (120, 114, 110))  # nose shine
    limb(512, 494, 512, 516, 3, INK)
    # smug closed-mouth smile, tongue just peeking out
    for a in range(205, 336, 3):
        t = math.radians(a)
        disc(int(512 + 38 * math.cos(t)), int(508 - 18 * math.sin(t)),
             3, INK)
    blob(512, 540, 19, 24, TONGUE, outline=2)
    # eyes looking up and away: saw nothing, knows nothing
    disc(460, 424, 18, INK)
    disc(564, 424, 18, INK)
    disc(467, 416, 7, FLUFF)
    disc(571, 416, 7, FLUFF)
    # brows arched high: who, me?
    for a in range(20, 161, 4):
        t = math.radians(a)
        disc(int(460 + 34 * math.cos(t)), int(398 - 20 * math.sin(t)),
             4, INK)
        disc(int(564 + 34 * math.cos(t)), int(398 - 20 * math.sin(t)),
             4, INK)
    # THE evidence: a tuft of sofa stuffing parked on his head
    fluff_puff(512, 318, 34)
    fluff_puff(476, 334, 20)
    fluff_puff(550, 336, 18)
    # red collar: only the lower arc, tucked under the chin
    paint(lambda x, y: abs(sd_ellipse(x, y, 512, 528, 108, 62)) - 13
          if y > 545 else 99.0,
          (390, 540, 634, 604), COLLAR)
    disc(512, 598, 17, TAG, outline=2)
    disc(512, 598, 7, GOLD_DARK)


def write_png(path):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw += canvas[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE,
                                         8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    room()
    sofa()
    explosion()
    dog()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else "output")
    os.makedirs(out, exist_ok=True)
    n = write_png(os.path.join(out, "entry.png"))
    assert n < 1024 * 1024, n
    print(f"entry.png {SIZE}x{SIZE} {n} bytes")


if __name__ == "__main__":
    main()
