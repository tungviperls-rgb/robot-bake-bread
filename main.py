#!/usr/bin/env python3
"""King of the Loaf: a proud little kitchen robot claims its sourdough.

Procedural, deterministic, standard-library-only rendering of a 1024x1024
PNG. The scene is drawn with anti-aliased signed-distance shapes onto an
in-memory RGB buffer and encoded as PNG with zlib. No network, no randomness,
no text in the image.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import math
import os
import struct
import zlib

SIZE = 1024

# Palette: warm bakery cream, mint robot, golden sourdough.
CREAM_TOP = (250, 238, 214)
CREAM_BOTTOM = (244, 214, 166)
ARCH = (196, 226, 205)
ARCH_EDGE = (150, 196, 170)
COUNTER = (176, 118, 72)
COUNTER_DARK = (150, 96, 56)
BOARD = (205, 154, 96)
BOARD_EDGE = (168, 116, 64)
CRUST_DARK = (146, 84, 36)
CRUST = (196, 122, 52)
CRUST_LIGHT = (222, 160, 84)
CRUMB = (246, 220, 168)
MINT = (126, 211, 183)
MINT_LIGHT = (172, 232, 205)
MINT_DARK = (62, 140, 116)
INK = (43, 64, 62)
FACE = (255, 248, 232)
CHEEK = (250, 164, 150)
CORAL = (240, 110, 92)
WHITE = (255, 253, 248)
FLOUR = (255, 255, 255)
GOLD = (244, 183, 64)


def clamp01(value):
    return 0.0 if value < 0.0 else 1.0 if value > 1.0 else value


class Canvas:
    """An RGB pixel buffer with anti-aliased SDF shape painters."""

    def __init__(self, size):
        self.size = size
        self.pixels = bytearray(size * size * 3)

    def blend(self, x, y, color, coverage):
        if coverage <= 0.0 or x < 0 or y < 0 or x >= self.size or y >= self.size:
            return
        i = (y * self.size + x) * 3
        inv = 1.0 - coverage
        self.pixels[i] = int(color[0] * coverage + self.pixels[i] * inv + 0.5)
        self.pixels[i + 1] = int(color[1] * coverage + self.pixels[i + 1] * inv + 0.5)
        self.pixels[i + 2] = int(color[2] * coverage + self.pixels[i + 2] * inv + 0.5)

    def paint(self, bbox, distance_fn, color, alpha=1.0):
        x0, y0, x1, y1 = bbox
        x0 = max(0, int(math.floor(x0)))
        y0 = max(0, int(math.floor(y0)))
        x1 = min(self.size - 1, int(math.ceil(x1)))
        y1 = min(self.size - 1, int(math.ceil(y1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                d = distance_fn(x + 0.5, y + 0.5)
                coverage = clamp01(0.5 - d) * alpha
                if coverage > 0.0:
                    self.blend(x, y, color, coverage)

    def vertical_gradient(self, top, bottom):
        for y in range(self.size):
            t = y / (self.size - 1)
            color = tuple(int(top[c] + (bottom[c] - top[c]) * t + 0.5) for c in range(3))
            row = bytes(color) * self.size
            start = y * self.size * 3
            self.pixels[start:start + self.size * 3] = row

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        def dist(px, py):
            q = math.hypot((px - cx) / rx, (py - cy) / ry)
            return (q - 1.0) * min(rx, ry)
        self.paint((cx - rx - 2, cy - ry - 2, cx + rx + 2, cy + ry + 2), dist, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def rounded_rect(self, x0, y0, x1, y1, radius, color, alpha=1.0):
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        hx, hy = (x1 - x0) / 2.0 - radius, (y1 - y0) / 2.0 - radius

        def dist(px, py):
            qx = abs(px - cx) - hx
            qy = abs(py - cy) - hy
            outside = math.hypot(max(qx, 0.0), max(qy, 0.0))
            inside = min(max(qx, qy), 0.0)
            return outside + inside - radius
        self.paint((x0 - 2, y0 - 2, x1 + 2, y1 + 2), dist, color, alpha)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        self.rounded_rect(x0, y0, x1, y1, 0.5, color, alpha)

    def thick_line(self, ax, ay, bx, by, width, color, alpha=1.0):
        half = width / 2.0
        dx, dy = bx - ax, by - ay
        length_sq = dx * dx + dy * dy

        def dist(px, py):
            t = 0.0 if length_sq == 0 else clamp01(((px - ax) * dx + (py - ay) * dy) / length_sq)
            return math.hypot(px - (ax + t * dx), py - (ay + t * dy)) - half
        pad = half + 2
        self.paint((min(ax, bx) - pad, min(ay, by) - pad,
                    max(ax, bx) + pad, max(ay, by) + pad), dist, color, alpha)

    def arc(self, cx, cy, radius, start_deg, end_deg, width, color, alpha=1.0):
        """Thick circular arc; angles in degrees, 0 = east, growing clockwise."""
        half = width / 2.0
        span = (end_deg - start_deg) % 360.0

        def dist(px, py):
            angle = math.degrees(math.atan2(py - cy, px - cx)) % 360.0
            rel = (angle - start_deg) % 360.0
            if rel <= span:
                return abs(math.hypot(px - cx, py - cy) - radius) - half
            # Outside the sweep: distance to the nearer endpoint.
            ends = []
            for deg in (start_deg, end_deg):
                rad = math.radians(deg)
                ends.append(math.hypot(px - (cx + radius * math.cos(rad)),
                                       py - (cy + radius * math.sin(rad))))
            return min(ends) - half
        pad = radius + half + 2
        self.paint((cx - pad, cy - pad, cx + pad, cy + pad), dist, color, alpha)

    def polygon(self, points, color, alpha=1.0):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]

        def dist(px, py):
            # Signed distance: min edge distance, sign from even-odd rule.
            best = 1e18
            inside = False
            n = len(points)
            for i in range(n):
                ax, ay = points[i]
                bx, by = points[(i + 1) % n]
                dx, dy = bx - ax, by - ay
                length_sq = dx * dx + dy * dy
                t = 0.0 if length_sq == 0 else clamp01(
                    ((px - ax) * dx + (py - ay) * dy) / length_sq)
                d = math.hypot(px - (ax + t * dx), py - (ay + t * dy))
                if d < best:
                    best = d
                if (ay > py) != (by > py):
                    cross_x = ax + (py - ay) * dx / dy
                    if px < cross_x:
                        inside = not inside
            return -best if inside else best
        self.paint((min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2),
                   dist, color, alpha)

    def sparkle(self, cx, cy, size, color):
        waist = size * 0.22
        points = [(cx, cy - size), (cx + waist, cy - waist), (cx + size, cy),
                  (cx + waist, cy + waist), (cx, cy + size),
                  (cx - waist, cy + waist), (cx - size, cy),
                  (cx - waist, cy - waist)]
        self.polygon(points, color)

    def heart(self, cx, cy, size, color):
        self.circle(cx - size * 0.42, cy - size * 0.28, size * 0.46, color)
        self.circle(cx + size * 0.42, cy - size * 0.28, size * 0.46, color)
        self.polygon([(cx - size * 0.82, cy - size * 0.05),
                      (cx + size * 0.82, cy - size * 0.05),
                      (cx, cy + size * 0.95)], color)


def draw_background(cv):
    cv.vertical_gradient(CREAM_TOP, CREAM_BOTTOM)
    # Simple bakery arch behind the pair, so the silhouette pops.
    cv.ellipse(512, 470, 408, 408, ARCH_EDGE)
    cv.rect(104, 470, 920, 830, ARCH_EDGE)
    cv.ellipse(512, 470, 388, 388, ARCH)
    cv.rect(124, 470, 900, 830, ARCH)
    # Counter the board rests on.
    cv.rect(0, 826, SIZE, SIZE, COUNTER)
    cv.rect(0, 826, SIZE, 846, COUNTER_DARK)
    for x in (150, 400, 650, 880):
        cv.thick_line(x, 860, x - 26, 1010, 5, COUNTER_DARK, alpha=0.35)


def draw_loaf(cv):
    # Wooden board under the loaf.
    cv.ellipse(512, 852, 392, 62, BOARD_EDGE)
    cv.ellipse(512, 842, 392, 62, BOARD)
    cv.ellipse(512, 838, 330, 44, BOARD_EDGE, alpha=0.35)
    # Lopsided loaf: main body, one big bulging right side, squashed top.
    cv.ellipse(478, 678, 356, 182, CRUST_DARK)
    cv.ellipse(764, 692, 158, 146, CRUST_DARK)
    cv.ellipse(478, 664, 348, 174, CRUST)
    cv.ellipse(764, 678, 150, 138, CRUST)
    # Warm highlight across the upper crust.
    cv.ellipse(420, 580, 250, 92, CRUST_LIGHT, alpha=0.55)
    cv.ellipse(770, 610, 96, 66, CRUST_LIGHT, alpha=0.5)
    # Scoring slashes opening to pale crumb, left and right of the robot.
    cv.arc(300, 700, 128, 196, 300, 30, CRUST_DARK, alpha=0.55)
    cv.arc(300, 700, 128, 200, 296, 19, CRUMB)
    cv.arc(736, 716, 104, 222, 330, 27, CRUST_DARK, alpha=0.55)
    cv.arc(736, 716, 104, 226, 326, 16, CRUMB)
    cv.arc(196, 748, 74, 210, 310, 20, CRUMB, alpha=0.85)
    # Flour dusting and a soft seat shadow where the robot sits.
    cv.ellipse(512, 528, 168, 40, CRUST_DARK, alpha=0.35)
    cv.ellipse(268, 612, 86, 30, FLOUR, alpha=0.4)
    cv.ellipse(812, 756, 74, 26, FLOUR, alpha=0.35)
    cv.ellipse(392, 782, 110, 28, FLOUR, alpha=0.28)
    # A little spilled flour on the counter, either side of the board.
    cv.ellipse(108, 902, 66, 20, FLOUR, alpha=0.75)
    cv.ellipse(924, 916, 56, 17, FLOUR, alpha=0.7)


def draw_robot(cv):
    # Raised victory arms, behind the body, with dark outline pass first.
    for ax, ay, bx, by in ((428, 448, 304, 318), (596, 448, 720, 318)):
        cv.thick_line(ax, ay, bx, by, 58, MINT_DARK)
        cv.thick_line(ax, ay, bx, by, 44, MINT)
    for hx, hy in ((296, 308), (728, 308)):
        cv.circle(hx, hy, 40, MINT_DARK)
        cv.circle(hx, hy, 33, MINT_LIGHT)
        cv.circle(hx - 10, hy - 8, 11, FLOUR, alpha=0.8)
    # Seat shadow squashing the crust, plus flour handprints either side of
    # the hips, so the robot reads as seated on the loaf, not standing on it.
    cv.ellipse(512, 562, 196, 44, CRUST_DARK, alpha=0.38)
    for hx in (322, 702):
        cv.circle(hx, 566, 26, FLOUR, alpha=0.5)
        for finger in (-24, -8, 8, 24):
            cv.circle(hx + finger, 532, 9, FLOUR, alpha=0.5)
    # Bent dangling legs: thigh out to the knee, shin hanging down the front
    # of the loaf, coral shoes kicking free of the crust.
    for hip, knee, ankle in (((462, 538), (406, 594), (416, 674)),
                             ((562, 538), (618, 594), (608, 674))):
        cv.thick_line(hip[0], hip[1], knee[0], knee[1], 54, MINT_DARK)
        cv.thick_line(knee[0], knee[1], ankle[0], ankle[1], 50, MINT_DARK)
        cv.thick_line(hip[0], hip[1], knee[0], knee[1], 40, MINT)
        cv.thick_line(knee[0], knee[1], ankle[0], ankle[1], 36, MINT)
    cv.ellipse(410, 692, 54, 31, INK)
    cv.ellipse(614, 692, 54, 31, INK)
    cv.ellipse(410, 684, 54, 28, CORAL)
    cv.ellipse(614, 684, 54, 28, CORAL)
    cv.ellipse(394, 674, 20, 9, WHITE, alpha=0.55)
    cv.ellipse(598, 674, 20, 9, WHITE, alpha=0.55)
    # Body with a cream belly panel and a coral heart.
    cv.rounded_rect(408, 398, 616, 566, 62, MINT_DARK)
    cv.rounded_rect(418, 406, 606, 558, 56, MINT)
    cv.ellipse(512, 492, 66, 58, FACE)
    cv.heart(512, 488, 34, CORAL)
    # Head with side ear knobs.
    cv.circle(388, 332, 34, MINT_DARK)
    cv.circle(636, 332, 34, MINT_DARK)
    cv.circle(388, 332, 24, CORAL)
    cv.circle(636, 332, 24, CORAL)
    cv.rounded_rect(388, 222, 636, 432, 78, MINT_DARK)
    cv.rounded_rect(398, 230, 626, 424, 72, MINT_LIGHT)
    cv.ellipse(512, 332, 96, 82, FACE)
    # Happy closed-arc eyes, open smile, rosy cheeks.
    cv.arc(466, 330, 24, 182, 358, 11, INK)
    cv.arc(558, 330, 24, 182, 358, 11, INK)
    cv.ellipse(512, 374, 30, 24, INK)
    cv.ellipse(512, 362, 30, 15, FACE)
    cv.ellipse(512, 386, 17, 10, CORAL)
    cv.ellipse(430, 366, 24, 15, CHEEK, alpha=0.85)
    cv.ellipse(594, 366, 24, 15, CHEEK, alpha=0.85)
    # Tilted chef hat: drooping right puff, band low over the head.
    cv.circle(452, 196, 56, (214, 220, 214))
    cv.circle(520, 168, 68, (214, 220, 214))
    cv.circle(586, 202, 52, (214, 220, 214))
    cv.circle(452, 188, 54, WHITE)
    cv.circle(520, 160, 66, WHITE)
    cv.circle(586, 194, 50, WHITE)
    cv.rounded_rect(428, 204, 600, 262, 26, (214, 220, 214))
    cv.rounded_rect(434, 200, 606, 254, 24, WHITE)
    # Flour dusting: hat, cheek, shoulder, belly edge.
    cv.circle(548, 150, 15, FLOUR, alpha=0.9)
    cv.circle(470, 176, 10, FLOUR, alpha=0.9)
    cv.circle(448, 300, 12, FLOUR, alpha=0.75)
    cv.circle(580, 452, 13, FLOUR, alpha=0.8)
    cv.circle(452, 528, 10, FLOUR, alpha=0.8)


def draw_sparkles(cv):
    cv.sparkle(212, 238, 34, GOLD)
    cv.sparkle(816, 222, 28, GOLD)
    cv.sparkle(862, 392, 20, GOLD)
    cv.sparkle(166, 420, 20, GOLD)
    cv.heart(252, 352, 17, CORAL)
    cv.heart(782, 330, 15, CORAL)


def render():
    cv = Canvas(SIZE)
    draw_background(cv)
    draw_loaf(cv)
    draw_robot(cv)
    draw_sparkles(cv)
    return cv


def encode_png(cv):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)  # filter type: none
        raw.extend(cv.pixels[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.png")
    with open(path, "wb") as handle:
        handle.write(encode_png(render()))
    print(path)


if __name__ == "__main__":
    main()
