#!/usr/bin/env python3
"""Editorial cartoon, drawn pixel by pixel with the stdlib only.

A golden retriever sits proudly in the middle of an exploded sofa
cushion, fluff everywhere, one piece stuck on his head, denying
everything. Writes entry.png (1024x1024, well under 1 MiB) to the
output directory. Deterministic: same pixels every run.
"""
import math
import os
import struct
import zlib

W = H = 1024  # gate: at most 1024x1024 and 1 MiB
px = bytearray(W * H * 3)

# Limited punchy palette: warm wall, blue sofa, golden dog, white fluff.
WALL = (243, 233, 215)
FLOOR = (196, 154, 108)
BOARD = (176, 136, 92)
SOFA = (70, 110, 140)
SOFA_D = (52, 84, 110)
CUSH = (88, 132, 165)
FLUFF = (252, 250, 244)
FLUFF_SH = (226, 222, 210)
GOLD = (222, 164, 74)
GOLD_D = (190, 132, 50)
CREAM = (248, 226, 182)
INK = (38, 34, 30)
PINK = (232, 130, 140)
RED = (196, 60, 60)
TAG = (240, 200, 90)


def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def puff(x, y, r):
    """One cushion-fluff cloud with a soft shadow underneath."""
    circle(x, y + 6, r, FLUFF_SH)
    circle(x, y, r, FLUFF)
    circle(x - r // 3, y - r // 3, max(6, r // 2), FLUFF)


def room():
    rect(0, 0, W, 760, WALL)
    rect(0, 760, W, H, FLOOR)
    for i in range(6):
        rect(0, 780 + i * 42, W, 784 + i * 42, BOARD)
    # Tilted picture frame: even the room is shocked.
    for dx in range(-4, 5):
        rect(120 + dx, 110 + dx * 2, 330 + dx, 128 + dx * 2, INK)
        rect(120 + dx, 300 + dx * 2, 330 + dx, 318 + dx * 2, INK)
    rect(120, 110, 138, 318, INK)
    rect(312, 110, 330, 318, INK)
    circle(225, 200, 42, TAG)               # sun in the painting
    ellipse(225, 275, 80, 26, (120, 170, 110))  # its hill


def sofa():
    rect(150, 380, 874, 700, SOFA)          # back
    rect(150, 380, 874, 430, SOFA_D)
    rect(110, 520, 230, 800, SOFA_D)        # arms
    rect(794, 520, 914, 800, SOFA_D)
    ellipse(170, 525, 62, 34, SOFA)
    ellipse(854, 525, 62, 34, SOFA)
    rect(180, 660, 844, 810, SOFA_D)        # base
    rect(210, 810, 250, 870, INK)           # legs
    rect(774, 810, 814, 870, INK)
    rect(235, 560, 420, 690, CUSH)          # side cushions survive
    rect(604, 560, 789, 690, CUSH)
    # The middle cushion did not: torn shell flaps around the dog.
    ellipse(512, 690, 150, 52, CUSH)
    ellipse(400, 640, 66, 30, SOFA_D)
    ellipse(624, 640, 66, 30, SOFA_D)
    ellipse(512, 716, 170, 40, FLUFF_SH)


def explosion():
    puffs = [(512, 470, 46), (400, 520, 34), (630, 510, 38),
             (300, 620, 30), (720, 620, 32), (450, 400, 26),
             (580, 390, 24), (250, 480, 22), (780, 470, 24),
             (360, 720, 36), (670, 725, 34), (512, 760, 40),
             (200, 760, 28), (830, 770, 30), (140, 880, 34),
             (880, 890, 36), (430, 880, 30), (610, 895, 28),
             (512, 320, 20), (330, 350, 18), (700, 345, 18),
             (180, 640, 20), (855, 650, 20), (512, 830, 26)]
    for x, y, r in puffs:
        puff(x, y, r)
    # A few feathers of fluff still falling.
    for x, y in [(300, 250), (730, 230), (620, 170), (410, 180),
                 (840, 330)]:
        circle(x, y, 13, FLUFF)
        circle(x - 10, y + 6, 9, FLUFF)


def dog():
    # Tail curving up the right side, mid-wag, fluff on the tip.
    for i in range(9):
        circle(628 + i * 17, 700 - i * 15, 27 - i, GOLD_D)
    circle(772, 572, 22, FLUFF)
    ellipse(408, 700, 56, 66, GOLD_D)       # haunches
    ellipse(616, 700, 56, 66, GOLD_D)
    ellipse(512, 600, 118, 128, GOLD)       # body, sitting upright
    ellipse(512, 640, 82, 92, CREAM)        # chest
    rect(448, 660, 492, 770, GOLD)          # front legs, very neat
    rect(532, 660, 576, 770, GOLD)
    ellipse(470, 778, 34, 18, GOLD_D)       # paws
    ellipse(554, 778, 34, 18, GOLD_D)
    for tx in (452, 470, 488, 536, 554, 572):
        rect(tx, 762, tx + 4, 790, INK)     # toe lines
    ellipse(408, 400, 44, 96, GOLD_D)       # long floppy ears
    ellipse(616, 400, 44, 96, GOLD_D)
    circle(512, 392, 108, GOLD)             # head held high
    ellipse(512, 448, 62, 46, CREAM)        # muzzle
    ellipse(512, 424, 26, 18, INK)          # nose
    rect(508, 440, 516, 462, INK)           # mouth line
    for a in range(200, 341, 4):            # smug little smile
        t = a * math.pi / 180
        put(int(512 + 34 * math.cos(t)), int(452 - 16 * math.sin(t)), INK)
        put(int(512 + 34 * math.cos(t)), int(453 - 16 * math.sin(t)), INK)
    ellipse(512, 492, 20, 26, PINK)         # tongue tip, unbothered
    circle(462, 378, 17, INK)               # eyes: zero guilt
    circle(562, 378, 17, INK)
    circle(468, 372, 6, FLUFF)
    circle(568, 372, 6, FLUFF)
    for dx in range(44):                    # raised eyebrows
        put(438 + dx, 338 - dx // 6, INK)
        put(438 + dx, 342 - dx // 6, INK)
        put(542 + dx, 338 - dx // 6, INK)
        put(542 + dx, 342 - dx // 6, INK)
    # Evidence he ignores: fluff stuck on his head.
    circle(512, 272, 30, FLUFF)
    circle(492, 258, 20, FLUFF)
    circle(534, 260, 18, FLUFF)
    # Collar with tag.
    for a in range(15, 166):
        t = a * math.pi / 180
        for w in range(14):
            put(int(512 + (104 - w) * math.cos(t)),
                int(478 + (58 - w // 2) * math.sin(t)), RED)
    circle(512, 548, 16, TAG)
    for a in range(3600):
        t = a / 10 * math.pi / 180
        for w in range(3):
            put(int(512 + (16 - w) * math.cos(t)),
                int(548 + (16 - w) * math.sin(t)), INK)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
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
    assert n <= 1024 * 1024, n
    print(f"entry.png {W}x{H} {n} bytes")


if __name__ == "__main__":
    main()
