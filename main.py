"""The Blue Paw Alibi.

A smug orange cat sits under a halo, eyes closed, while a trail of
bright blue pawprints walks straight from a tipped paint can to the
one blue paw it is politely holding up.
"""
import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * H))

    def put(self, x, y, col):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(col)

    def rect(self, x0, y0, x1, y1, col):
        x0, x1 = max(0, int(x0)), min(W, int(x1))
        row = bytes(col) * max(0, x1 - x0)
        for y in range(max(0, int(y0)), min(H, int(y1))):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, col):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            half = rx * math.sqrt(1 - t * t)
            self.rect(cx - half, y, cx + half, y + 1, col)

    def circle(self, cx, cy, r, col):
        self.ellipse(cx, cy, r, r, col)

    def poly(self, pts, col):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (y - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(xs[i], y, xs[i + 1], y + 1, col)

    def line(self, x0, y0, x1, y1, width, col):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
        for s in range(steps + 1):
            t = s / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, col)

    def curve(self, pts, width, col):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            self.line(ax, ay, bx, by, width, col)

    def ring(self, cx, cy, rx, ry, width, col):
        for deg in range(0, 360, 2):
            a = math.radians(deg)
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a), width / 2, col)

    def save(self, path):
        raw = bytearray()
        stride = W * 3
        for y in range(H):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as fh:
            fh.write(png)


# palette
WALL = (250, 238, 214)
FLOOR = (222, 184, 135)
FLOOR_LINE = (198, 155, 105)
ORANGE = (244, 141, 44)
ORANGE_DARK = (214, 105, 28)
CREAM = (255, 241, 220)
PINK = (247, 168, 184)
INK = (52, 40, 36)
BLUE = (28, 96, 235)
BLUE_DARK = (18, 64, 170)
SILVER = (176, 184, 196)
SILVER_DARK = (120, 130, 145)
GOLD = (255, 196, 0)


def paw(c, cx, cy, scale, col, angle=0.0):
    """One pawprint: a pad plus four toes, rotated by angle degrees."""
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def place(dx, dy, rx, ry):
        c.ellipse(cx + dx * ca - dy * sa, cy + dx * sa + dy * ca, rx, ry, col)

    place(0, 12 * scale, 30 * scale, 24 * scale)
    for dx, dy in ((-34, -14), (-12, -26), (12, -26), (34, -14)):
        place(dx * scale, dy * scale, 11 * scale, 15 * scale)


def draw():
    c = Canvas(WALL)
    c.rect(0, 700, W, H, FLOOR)
    for x in range(-200, W, 170):
        c.line(x, 700, x - 90, H, 6, FLOOR_LINE)
    c.rect(0, 692, W, 706, FLOOR_LINE)
    # a plain picture frame on the wall, slightly crooked
    c.poly([(96, 96), (330, 78), (344, 300), (110, 318)], (140, 96, 60))
    c.poly([(122, 122), (306, 108), (316, 276), (134, 290)], (190, 224, 240))
    c.circle(258, 160, 34, GOLD)
    c.poly([(140, 286), (220, 196), (292, 282)], (110, 170, 110))

    # ---- tipped paint can, bottom left, spilling blue ----
    c.ellipse(215, 880, 185, 52, BLUE)          # the spill puddle
    c.ellipse(330, 905, 120, 36, BLUE)
    c.ellipse(120, 905, 90, 30, BLUE_DARK)
    # can body lying on its side
    c.poly([(120, 760), (300, 720), (340, 850), (160, 890)], SILVER)
    c.poly([(150, 782), (292, 748), (318, 830), (176, 862)], BLUE)
    c.ellipse(322, 785, 34, 66, SILVER_DARK)    # open rim
    c.ellipse(322, 785, 24, 54, BLUE_DARK)      # paint inside the rim
    c.curve([(150, 745), (210, 690), (300, 700)], 10, SILVER_DARK)  # handle

    # ---- the giveaway: pawprints march from the spill to the cat ----
    trail = [
        (400, 905, 1.05, -18),
        (500, 855, 1.05, 14),
        (585, 920, 1.1, -14),
        (672, 862, 1.1, 16),
        (748, 918, 1.15, -10),
    ]
    for x, y, s, a in trail:
        paw(c, x, y, s, BLUE, a)

    # ---- the suspect: sitting very properly, top right ----
    cx, ground = 790, 880
    # tail curled around the side, tip dipped blue
    c.curve([(cx + 110, ground - 40), (cx + 182, ground - 66),
             (cx + 186, ground - 168), (cx + 140, ground - 222)], 50, ORANGE)
    c.circle(cx + 140, ground - 222, 26, BLUE)
    c.circle(cx + 148, ground - 240, 15, BLUE)
    # haunches and body
    c.ellipse(cx - 95, ground - 55, 78, 62, ORANGE_DARK)
    c.ellipse(cx + 95, ground - 55, 78, 62, ORANGE_DARK)
    c.ellipse(cx, ground - 185, 128, 175, ORANGE)
    c.ellipse(cx, ground - 150, 74, 118, CREAM)          # chest bib
    for i, dy in enumerate((-300, -262, -224)):          # back stripes peek out
        c.line(cx - 118, ground + dy, cx - 82, ground + dy + 14, 15, ORANGE_DARK)
        c.line(cx + 118, ground + dy, cx + 82, ground + dy + 14, 15, ORANGE_DARK)
    # front legs: left one planted, right one raised in an oath
    c.rect(cx - 72, ground - 190, cx - 22, ground - 18, ORANGE)
    c.ellipse(cx - 47, ground - 14, 40, 20, CREAM)
    c.line(cx + 62, ground - 205, cx + 138, ground - 300, 46, ORANGE)
    # the raised paw is BLUE, pad facing the viewer
    paw(c, cx + 152, ground - 338, 1.15, BLUE, 8)
    # head
    hy = ground - 445
    c.poly([(cx - 118, hy - 55), (cx - 96, hy - 175), (cx - 28, hy - 100)], ORANGE)
    c.poly([(cx + 118, hy - 55), (cx + 96, hy - 175), (cx + 28, hy - 100)], ORANGE)
    c.poly([(cx - 100, hy - 78), (cx - 90, hy - 142), (cx - 48, hy - 98)], PINK)
    c.poly([(cx + 100, hy - 78), (cx + 90, hy - 142), (cx + 48, hy - 98)], PINK)
    c.circle(cx, hy, 128, ORANGE)
    c.ellipse(cx, hy + 58, 72, 52, CREAM)                # muzzle
    for dx in (-46, 0, 46):                              # forehead stripes
        c.line(cx + dx, hy - 122, cx + dx, hy - 84, 14, ORANGE_DARK)
    # eyes shut in serene denial, brows up
    c.curve([(cx - 86, hy - 8), (cx - 58, hy - 30), (cx - 28, hy - 8)], 11, INK)
    c.curve([(cx + 28, hy - 8), (cx + 58, hy - 30), (cx + 86, hy - 8)], 11, INK)
    c.line(cx - 88, hy - 62, cx - 30, hy - 74, 9, ORANGE_DARK)
    c.line(cx + 88, hy - 62, cx + 30, hy - 74, 9, ORANGE_DARK)
    c.poly([(cx - 15, hy + 34), (cx + 15, hy + 34), (cx, hy + 54)], PINK)
    c.curve([(cx, hy + 54), (cx - 4, hy + 72), (cx - 26, hy + 76)], 8, INK)
    c.curve([(cx, hy + 54), (cx + 4, hy + 72), (cx + 26, hy + 76)], 8, INK)
    for side in (-1, 1):                                 # whiskers
        for dy in (30, 52, 74):
            c.line(cx + side * 52, hy + dy, cx + side * 168, hy + dy - 16, 6, (255, 255, 255))
    # one blue smudge on the cheek it swears it never touched
    c.ellipse(cx - 96, hy + 44, 20, 13, BLUE)
    # halo, perfectly level
    c.ring(cx, hy - 205, 86, 24, 17, GOLD)
    return c


def main():
    os.makedirs("/output", exist_ok=True)
    draw().save("/output/entry.png")


if __name__ == "__main__":
    main()
