#!/usr/bin/env python3
"""Bread Backpack: a proud little robot carries its giant sourdough home.

Procedural, deterministic, standard-library-only rendering of a 1024x1024
PNG. Anti-aliased signed-distance shapes (ellipses, rounded rectangles,
capsules, polygons, arcs) are painted onto an in-memory RGB buffer and
encoded as PNG with zlib. No network, no randomness, no text in the image.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import math
import os
import struct
import zlib

SIZE = 1024

# Warm bakery palette: cream walls, mint robot, golden sourdough, coral straps.
CREAM_TOP = (253, 241, 219)
CREAM_BOT = (247, 208, 158)
HALO_PEACH = (250, 216, 172)
HALO_MINT = (206, 233, 211)
WOOD = (178, 120, 72)
WOOD_DARK = (146, 94, 54)
BOARD = (210, 160, 102)
CRUST_DARK = (140, 79, 33)
CRUST = (198, 124, 53)
CRUST_LIGHT = (226, 165, 88)
CRUMB = (248, 224, 172)
MINT = (124, 212, 182)
MINT_LIGHT = (174, 234, 207)
MINT_DARK = (58, 138, 113)
INK = (41, 62, 60)
FACE = (255, 249, 233)
CHEEK = (251, 165, 150)
CORAL = (241, 109, 91)
CORAL_DARK = (205, 76, 62)
WHITE = (255, 253, 248)
SHADE = (226, 230, 222)
GOLD = (245, 184, 64)
SKY = (130, 196, 232)
PINK = (248, 140, 150)


def _clamp01(v):
    return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v


class Canvas:
    """RGB pixel buffer with anti-aliased SDF painters (bounding-box culled)."""

    def __init__(self, size):
        self.size = size
        self.px = bytearray(size * size * 3)

    def gradient(self, top, bottom):
        n = self.size
        for y in range(n):
            t = y / (n - 1)
            r = int(top[0] + (bottom[0] - top[0]) * t + 0.5)
            g = int(top[1] + (bottom[1] - top[1]) * t + 0.5)
            b = int(top[2] + (bottom[2] - top[2]) * t + 0.5)
            row = bytes((r, g, b)) * n
            self.px[y * n * 3:(y + 1) * n * 3] = row

    def _blend(self, x, y, color, cov):
        if cov <= 0.0 or x < 0 or y < 0 or x >= self.size or y >= self.size:
            return
        i = (y * self.size + x) * 3
        inv = 1.0 - cov
        self.px[i] = int(color[0] * cov + self.px[i] * inv + 0.5)
        self.px[i + 1] = int(color[1] * cov + self.px[i + 1] * inv + 0.5)
        self.px[i + 2] = int(color[2] * cov + self.px[i + 2] * inv + 0.5)

    def _paint(self, x0, y0, x1, y1, color, alpha, sdf):
        n = self.size
        xa, xb = max(0, int(x0)), min(n - 1, int(x1) + 1)
        ya, yb = max(0, int(y0)), min(n - 1, int(y1) + 1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                cov = _clamp01(0.5 - sdf(x + 0.5, y + 0.5)) * alpha
                if cov > 0.0:
                    self._blend(x, y, color, cov)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0, alpha=1.0):
        c, s = math.cos(rot), math.sin(rot)
        ext = math.hypot(rx, ry) + 2

        def sdf(x, y):
            dx, dy = x - cx, y - cy
            u = (dx * c + dy * s) / rx
            v = (-dx * s + dy * c) / ry
            return (math.hypot(u, v) - 1.0) * min(rx, ry)

        self._paint(cx - ext, cy - ext, cx + ext, cy + ext, color, alpha, sdf)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha=alpha)

    def rrect(self, cx, cy, hw, hh, rad, color, rot=0.0, alpha=1.0):
        c, s = math.cos(rot), math.sin(rot)
        ext = math.hypot(hw, hh) + 2

        def sdf(x, y):
            dx, dy = x - cx, y - cy
            u = abs(dx * c + dy * s) - (hw - rad)
            v = abs(-dx * s + dy * c) - (hh - rad)
            ax, ay = max(u, 0.0), max(v, 0.0)
            return math.hypot(ax, ay) + min(max(u, v), 0.0) - rad

        self._paint(cx - ext, cy - ext, cx + ext, cy + ext, color, alpha, sdf)

    def capsule(self, x1, y1, x2, y2, width, color, alpha=1.0):
        r = width / 2.0
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy or 1.0

        def sdf(x, y):
            t = _clamp01(((x - x1) * dx + (y - y1) * dy) / length2)
            return math.hypot(x - (x1 + dx * t), y - (y1 + dy * t)) - r

        self._paint(min(x1, x2) - r - 2, min(y1, y2) - r - 2,
                    max(x1, x2) + r + 2, max(y1, y2) + r + 2, color, alpha, sdf)

    def polygon(self, points, color, alpha=1.0):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        edges = list(zip(points, points[1:] + points[:1]))

        def sdf(x, y):
            inside = False
            best = 1e18
            for (ax, ay), (bx, by) in edges:
                if (ay > y) != (by > y):
                    if x < ax + (y - ay) * (bx - ax) / (by - ay):
                        inside = not inside
                dx, dy = bx - ax, by - ay
                t = _clamp01(((x - ax) * dx + (y - ay) * dy) /
                             (dx * dx + dy * dy or 1.0))
                d = math.hypot(x - (ax + dx * t), y - (ay + dy * t))
                best = min(best, d)
            return -best if inside else best

        self._paint(min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2,
                    color, alpha, sdf)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color, alpha=1.0):
        steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 6))
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.capsule(prev[0], prev[1], pt[0], pt[1], width, color, alpha)
            prev = pt

    def sparkle(self, cx, cy, r, color):
        pts = []
        for i in range(8):
            ang = math.pi / 4 * i - math.pi / 2
            rad = r if i % 2 == 0 else r * 0.32
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
        self.polygon(pts, color)

    def save_png(self, path):
        n = self.size
        raw = bytearray()
        stride = n * 3
        for y in range(n):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


def draw_background(cv):
    cv.gradient(CREAM_TOP, CREAM_BOT)
    cv.ellipse(512, 475, 445, 445, HALO_PEACH)
    cv.ellipse(512, 475, 392, 392, HALO_MINT)
    # Bunting across the top.
    cv.arc(512, -160, 560, 300, math.radians(38), math.radians(142),
           5, WOOD_DARK, alpha=0.55)
    flag_colors = [CORAL, GOLD, MINT, PINK]
    for i in range(9):
        a = math.radians(48 + i * 10.5)
        x = 512 + 560 * math.cos(a)
        y = -160 + 300 * math.sin(a)
        cv.polygon([(x - 30, y), (x + 30, y), (x, y + 52)],
                   flag_colors[i % 4])
    # Quiet shelves with jars at both edges.
    for side_x in (92, 932):
        for shelf_y in (300, 470):
            cv.rrect(side_x, shelf_y + 46, 78, 9, 6, WOOD)
            for j, (jw, jh, jc) in enumerate(
                    [(30, 62, GOLD), (26, 48, CORAL), (32, 56, MINT)]):
                jx = side_x - 48 + j * 48
                cv.rrect(jx, shelf_y + 40 - jh / 2, jw / 2, jh / 2, 8, jc)
                cv.rrect(jx, shelf_y + 36 - jh, jw / 2 + 3, 7, 5, WOOD_DARK)
    # Hanging spoon and ladle.
    cv.capsule(70, 150, 70, 235, 10, WOOD_DARK)
    cv.ellipse(70, 262, 24, 34, BOARD)
    cv.capsule(954, 150, 954, 230, 10, WOOD_DARK)
    cv.circle(954, 258, 30, BOARD)
    cv.circle(954, 258, 20, WOOD)
    # Counter, board and plank lines.
    cv.rrect(512, 945, 540, 95, 4, WOOD)
    cv.rrect(512, 852, 540, 14, 6, WOOD_DARK)
    for px in (150, 360, 665, 875):
        cv.capsule(px, 875, px - 18, 1020, 5, WOOD_DARK, alpha=0.45)
    cv.ellipse(512, 892, 392, 60, BOARD)
    cv.ellipse(512, 886, 392, 58, (222, 178, 120))


def draw_loaf(cv):
    rot = math.radians(-14)
    # Giant lopsided sourdough, tilted, worn like a backpack.
    cv.ellipse(528, 372, 352, 246, CRUST_DARK, rot=rot)
    cv.ellipse(522, 364, 342, 236, CRUST, rot=rot)
    cv.ellipse(470, 300, 262, 168, CRUST_LIGHT, rot=rot, alpha=0.85)
    cv.ellipse(660, 455, 150, 105, CRUST_DARK, rot=rot, alpha=0.35)
    # Scoring: short, wide, leaf-shaped cuts opening to pale crumb.
    for (x, y) in [(612, 228), (726, 322), (292, 372)]:
        cv.ellipse(x, y, 74, 23, CRUST_DARK, rot=math.radians(-28), alpha=0.55)
        cv.ellipse(x, y - 4, 68, 19, CRUMB, rot=math.radians(-28))
        cv.ellipse(x, y - 6, 42, 10, FACE, rot=math.radians(-28))
    # Flour dusting on the crust.
    for (x, y, rx, ry) in [(360, 440, 64, 30), (520, 196, 76, 30),
                           (756, 442, 52, 40)]:
        cv.ellipse(x, y, rx, ry, WHITE, rot=rot, alpha=0.38)
    cv.sparkle(168, 300, 30, GOLD)
    cv.sparkle(862, 252, 36, GOLD)
    cv.sparkle(806, 540, 24, GOLD)
    cv.sparkle(206, 560, 22, GOLD)


def draw_straps(cv):
    # Coral apron straps hugging the crust in a curve, never poking past
    # the loaf silhouette: this loaf is a backpack, not a pair of poles.
    strap_paths = [
        [(398, 198), (362, 330), (364, 492), (384, 648)],
        [(652, 182), (688, 322), (674, 492), (652, 648)],
    ]
    for path in strap_paths:
        for width, color in [(54, CORAL_DARK), (43, CORAL)]:
            for (x1, y1), (x2, y2) in zip(path, path[1:]):
                cv.capsule(x1, y1, x2, y2, width, color)
        # Cream stitching down the middle of each strap.
        for (x1, y1), (x2, y2) in zip(path, path[1:]):
            for t in (0.18, 0.42, 0.66, 0.9):
                sx = x1 + (x2 - x1) * t
                sy = y1 + (y2 - y1) * t
                cv.capsule(sx, sy - 9, sx, sy + 9, 6, FACE, alpha=0.75)
    # Gold buckles low on each strap, beside the body.
    cv.rrect(380, 604, 31, 25, 8, GOLD, rot=math.radians(6))
    cv.rrect(660, 596, 31, 25, 8, GOLD, rot=math.radians(-6))
    cv.rrect(380, 604, 17, 12, 5, CORAL_DARK, rot=math.radians(6))
    cv.rrect(660, 596, 17, 12, 5, CORAL_DARK, rot=math.radians(-6))


def limb(cv, x1, y1, x2, y2, width):
    cv.capsule(x1, y1, x2, y2, width + 14, MINT_DARK)
    cv.capsule(x1, y1, x2, y2, width, MINT)


def draw_robot(cv):
    # Wobbly bent legs, staggered under the weight.
    limb(cv, 448, 740, 388, 812, 46)
    limb(cv, 388, 812, 362, 878, 40)
    limb(cv, 562, 740, 636, 802, 46)
    limb(cv, 636, 802, 676, 868, 40)
    for (x, y, rot) in [(348, 894, -0.08), (694, 884, 0.1)]:
        cv.ellipse(x, y + 8, 64, 24, CORAL_DARK, rot=rot)
        cv.ellipse(x, y, 62, 25, CORAL, rot=rot)
        cv.ellipse(x - 18, y - 8, 26, 10, FACE, rot=rot, alpha=0.55)
    # Wobble motion arcs at the knees.
    cv.arc(388, 812, 58, 58, math.radians(150), math.radians(215), 7,
           INK, alpha=0.5)
    cv.arc(636, 802, 58, 58, math.radians(-35), math.radians(30), 7,
           INK, alpha=0.5)
    # Left arm gripping its strap; right arm up with a proud thumb.
    limb(cv, 392, 668, 338, 600, 42)
    limb(cv, 338, 600, 358, 560, 38)
    cv.circle(360, 552, 36, MINT_DARK)
    cv.circle(360, 552, 30, FACE)
    limb(cv, 618, 662, 706, 612, 42)
    limb(cv, 706, 612, 728, 528, 38)
    cv.capsule(730, 528, 736, 452, 34, MINT_DARK)
    cv.capsule(730, 528, 736, 452, 26, FACE)
    cv.circle(728, 532, 40, MINT_DARK)
    cv.circle(728, 532, 34, FACE)
    for fx in (706, 728, 750):
        cv.arc(fx, 540, 11, 13, math.radians(200), math.radians(340), 5,
               MINT_DARK, alpha=0.7)
    # Hunched body with cream belly, apron pocket and flour handprints.
    cv.rrect(505, 692, 148, 132, 60, MINT_DARK, rot=math.radians(3))
    cv.rrect(505, 688, 140, 125, 56, MINT, rot=math.radians(3))
    cv.ellipse(505, 716, 96, 86, FACE)
    cv.rrect(505, 762, 52, 34, 12, CORAL)
    cv.rrect(505, 748, 52, 10, 5, CORAL_DARK)
    for by in (655, 690):
        cv.circle(505, by, 9, GOLD)
    for (x, y) in [(452, 700), (560, 735), (480, 770)]:
        cv.ellipse(x, y, 26, 18, WHITE, alpha=0.55)
    cv.ellipse(505, 600, 60, 26, MINT_LIGHT)


def draw_head(cv):
    # Ears over the straps.
    for ex in (350, 652):
        cv.circle(ex, 522, 34, MINT_DARK)
        cv.circle(ex, 522, 27, MINT)
        cv.circle(ex, 522, 13, CORAL)
    cv.ellipse(501, 518, 162, 138, MINT_DARK)
    cv.ellipse(501, 512, 155, 132, MINT)
    cv.ellipse(501, 526, 128, 106, FACE)
    # Flour dust on the head.
    for (x, y, rx, ry) in [(405, 445, 42, 22), (600, 455, 36, 20),
                           (501, 420, 52, 20)]:
        cv.ellipse(x, y, rx, ry, WHITE, alpha=0.6)
    # Big proud eyes looking at the viewer.
    for ex in (454, 550):
        cv.ellipse(ex, 512, 21, 31, INK)
        cv.circle(ex - 7, 500, 8, WHITE)
        cv.circle(ex + 6, 524, 4, WHITE)
    cv.arc(454, 478, 30, 16, math.radians(195), math.radians(330), 8, INK)
    cv.arc(550, 478, 30, 16, math.radians(210), math.radians(345), 8, INK)
    # Rosy cheeks, floury nose, open grin with tongue.
    cv.ellipse(408, 562, 30, 19, CHEEK, alpha=0.85)
    cv.ellipse(596, 562, 30, 19, CHEEK, alpha=0.85)
    cv.ellipse(502, 546, 14, 10, CORAL)
    cv.circle(498, 542, 5, WHITE, alpha=0.9)
    cv.ellipse(502, 588, 44, 32, INK)
    cv.ellipse(502, 572, 46, 24, FACE)
    cv.ellipse(502, 602, 26, 15, PINK)
    cv.arc(502, 580, 44, 30, math.radians(15), math.radians(165), 7, INK)
    # Sweat drops flying from the effort.
    for (x, y, s) in [(312, 438, 1.0), (694, 428, 1.15), (330, 372, 0.8)]:
        cv.polygon([(x, y - 30 * s), (x - 16 * s, y + 12 * s),
                    (x + 16 * s, y + 12 * s)], SKY)
        cv.circle(x, y + 12 * s, 16 * s, SKY)
        cv.circle(x - 5 * s, y + 6 * s, 5 * s, WHITE, alpha=0.85)


def draw_hat(cv):
    # Chef hat sliding sideways under the strain.
    for (x, y, r) in [(352, 362, 56), (428, 330, 70), (504, 356, 58)]:
        cv.circle(x, y, r + 5, SHADE)
        cv.circle(x, y, r, WHITE)
    cv.ellipse(428, 356, 66, 34, SHADE, alpha=0.5)
    cv.rrect(428, 402, 104, 34, 16, SHADE, rot=math.radians(-13))
    cv.rrect(428, 396, 104, 32, 16, WHITE, rot=math.radians(-13))
    for (x, y) in [(372, 392), (428, 382), (484, 372)]:
        cv.circle(x, y, 8, GOLD)
    cv.arc(300, 330, 52, 52, math.radians(120), math.radians(200), 7,
           INK, alpha=0.45)


def draw_foreground(cv):
    # Flour footprints trailing in from the left: it carried the loaf here.
    steps = [(150, 938), (215, 918), (282, 934), (338, 908)]
    for i, (x, y) in enumerate(steps):
        cv.ellipse(x, y, 30, 15, WHITE, rot=math.radians(-18), alpha=0.8)
        cv.ellipse(x + 26, y - 12, 12, 8, WHITE,
                   rot=math.radians(-18), alpha=0.8)
    # Flour puffs at the feet.
    for (x, y, r) in [(300, 884, 26), (752, 872, 30), (712, 900, 20)]:
        cv.circle(x, y, r, WHITE, alpha=0.65)
    # Flour sack, bottom left.
    cv.rrect(108, 918, 62, 72, 26, FACE)
    cv.rrect(108, 918, 62, 72, 26, SHADE, alpha=0.35)
    cv.polygon([(70, 862), (146, 862), (122, 826), (94, 826)], FACE)
    cv.capsule(72, 866, 144, 866, 12, CORAL)
    cv.ellipse(108, 922, 34, 26, CRUMB)
    cv.sparkle(108, 922, 18, GOLD)
    # Rolling pin, bottom right.
    cv.capsule(806, 936, 952, 900, 44, BOARD)
    cv.capsule(806, 936, 952, 900, 30, (226, 184, 128))
    cv.capsule(772, 944, 810, 935, 18, WOOD_DARK)
    cv.capsule(948, 901, 986, 892, 18, WOOD_DARK)
    # Wheat stalks leaning by the sack.
    for lean in (-14, 0, 14):
        cv.capsule(196, 952, 196 + lean, 862, 6, GOLD)
        for k in range(4):
            gy = 866 + k * 20
            gx = 196 + lean * (952 - gy) / 90
            cv.ellipse(gx - 12, gy, 13, 7, GOLD, rot=math.radians(-35))
            cv.ellipse(gx + 12, gy, 13, 7, CRUST_LIGHT, rot=math.radians(35))


def render():
    cv = Canvas(SIZE)
    draw_background(cv)
    cv.ellipse(512, 900, 340, 40, INK, alpha=0.16)
    draw_loaf(cv)
    draw_straps(cv)
    draw_robot(cv)
    draw_head(cv)
    draw_hat(cv)
    draw_foreground(cv)
    return cv


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.png")
    size = render().save_png(path)
    print(f"wrote {path} ({SIZE}x{SIZE}, {size} bytes)")


if __name__ == "__main__":
    main()
