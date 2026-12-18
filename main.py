#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread (v2).

A small flour-dusted kitchen robot triumphantly hoists a giant lopsided
sourdough loaf overhead on a comically too-small tray -- and the loaf,
not the robot, wears the chef hat. Pure Python 3 standard library:
procedural drawing on a 2x supersampled buffer, box-downscaled and
written as a deterministic 1024x1024 PNG. No text anywhere in the image.

Output: $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
SS = 2                      # supersampling factor for anti-aliasing
IW, IH = W * SS, H * SS

# ---------------------------------------------------------------- palette
CREAM      = (255, 243, 219)
WALL_TOP   = (255, 233, 199)
WALL_BOT   = (255, 214, 165)
TILE       = (196, 232, 219)
TILE_LINE  = (158, 205, 190)
WOOD       = (176, 116, 72)
WOOD_DARK  = (140, 88, 54)
WOOD_LIGHT = (205, 146, 96)
TEAL       = (64, 160, 158)
TEAL_DARK  = (38, 110, 112)
MINT       = (140, 224, 205)
MINT_LIGHT = (188, 242, 226)
CORAL      = (248, 112, 96)
CORAL_DARK = (214, 76, 66)
PINK       = (255, 168, 160)
INK        = (52, 44, 52)
WHITE      = (255, 255, 255)
CRUST      = (214, 138, 62)
CRUST_DARK = (172, 98, 40)
CRUST_LITE = (240, 178, 96)
SCORE      = (252, 230, 184)
GOLD       = (255, 196, 64)
SILVER     = (206, 216, 224)
SILVER_DK  = (150, 164, 176)
SKY        = (168, 224, 248)
SUN        = (255, 214, 92)
LEAF       = (110, 190, 110)
WHEAT      = (232, 188, 96)

buf = bytearray(IW * IH * 3)


# ---------------------------------------------------------------- primitives
def _span(y, x0, x1, color):
    """Fill horizontal span on internal row y (internal coords)."""
    if y < 0 or y >= IH:
        return
    x0 = max(0, x0)
    x1 = min(IW - 1, x1)
    if x1 < x0:
        return
    i = (y * IW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def _blend_span(y, x0, x1, color, alpha):
    if y < 0 or y >= IH:
        return
    x0 = max(0, x0)
    x1 = min(IW - 1, x1)
    r, g, b = color
    ia = 1.0 - alpha
    for x in range(x0, x1 + 1):
        i = (y * IW + x) * 3
        buf[i] = int(buf[i] * ia + r * alpha)
        buf[i + 1] = int(buf[i + 1] * ia + g * alpha)
        buf[i + 2] = int(buf[i + 2] * ia + b * alpha)


def rect(x, y, w, h, color):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _span(yy, int(x * SS), int((x + w) * SS) - 1, color)


def vgradient(x, y, w, h, top, bot):
    steps = int(h * SS)
    for k in range(steps):
        t = k / max(1, steps - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        _span(int(y * SS) + k, int(x * SS), int((x + w) * SS) - 1, c)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    y0, y1 = int((cy - ry) * SS), int((cy + ry) * SS)
    for yy in range(y0, y1 + 1):
        dy = (yy / SS - cy) / ry
        if abs(dy) > 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        if alpha >= 1.0:
            _span(yy, int((cx - dx) * SS), int((cx + dx) * SS), color)
        else:
            _blend_span(yy, int((cx - dx) * SS), int((cx + dx) * SS),
                        color, alpha)


def rot_ellipse(cx, cy, rx, ry, deg, color):
    """Rotated filled ellipse via inverse rotation over its bounding box."""
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    ext = math.sqrt(rx * rx + ry * ry)
    x0, x1 = int((cx - ext) * SS), int((cx + ext) * SS)
    y0, y1 = int((cy - ext) * SS), int((cy + ext) * SS)
    for yy in range(y0, y1 + 1):
        py = yy / SS - cy
        for xx in range(x0, x1 + 1):
            px = xx / SS - cx
            u = (px * ca + py * sa) / rx
            v = (-px * sa + py * ca) / ry
            if u * u + v * v <= 1.0:
                i = (yy * IW + xx) * 3
                if 0 <= xx < IW and 0 <= yy < IH:
                    buf[i:i + 3] = bytes(color)


def rrect(x, y, w, h, r, color):
    y0, y1 = int(y * SS), int((y + h) * SS)
    for yy in range(y0, y1):
        py = yy / SS
        if py < y + r:
            dy = (y + r - py) / r
            inset = r - r * math.sqrt(max(0.0, 1 - dy * dy))
        elif py > y + h - r:
            dy = (py - (y + h - r)) / r
            inset = r - r * math.sqrt(max(0.0, 1 - dy * dy))
        else:
            inset = 0.0
        _span(yy, int((x + inset) * SS), int((x + w - inset) * SS) - 1, color)


def poly(points, color):
    """Scanline polygon fill. points in output coords."""
    ys = [p[1] for p in points]
    y0, y1 = int(min(ys) * SS), int(max(ys) * SS)
    n = len(points)
    for yy in range(y0, y1 + 1):
        py = yy / SS
        xs = []
        for i in range(n):
            x1, y1p = points[i]
            x2, y2p = points[(i + 1) % n]
            if (y1p <= py < y2p) or (y2p <= py < y1p):
                xs.append(x1 + (py - y1p) * (x2 - x1) / (y2p - y1p))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            _span(yy, int(xs[k] * SS), int(xs[k + 1] * SS), color)


def line(x1, y1, x2, y2, width, color):
    """Thick round-capped segment."""
    r = width / 2
    x0 = int((min(x1, x2) - r) * SS)
    x1b = int((max(x1, x2) + r) * SS)
    y0 = int((min(y1, y2) - r) * SS)
    y1b = int((max(y1, y2) + r) * SS)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(y0, y1b + 1):
        py = yy / SS
        for xx in range(x0, x1b + 1):
            if not (0 <= xx < IW and 0 <= yy < IH):
                continue
            px = xx / SS
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length2))
            ddx = px - (x1 + t * dx)
            ddy = py - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                i = (yy * IW + xx) * 3
                buf[i:i + 3] = bytes(color)


def polyline(points, width, color):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, color)


def sparkle(cx, cy, r, color=GOLD):
    poly([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
          (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
          (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
          (cx - r * 0.22, cy - r * 0.22)], color)


def heart(cx, cy, s, color):
    ellipse(cx - s * 0.42, cy - s * 0.25, s * 0.45, s * 0.45, color)
    ellipse(cx + s * 0.42, cy - s * 0.25, s * 0.45, s * 0.45, color)
    poly([(cx - s * 0.82, cy - s * 0.05), (cx + s * 0.82, cy - s * 0.05),
          (cx, cy + s * 0.95)], color)


# ---------------------------------------------------------------- scene
def draw_kitchen():
    vgradient(0, 0, W, 800, WALL_TOP, WALL_BOT)
    # tiled backsplash band
    rect(0, 470, W, 240, TILE)
    for tx in range(0, W, 86):
        rect(tx, 470, 4, 240, TILE_LINE)
    for ty in (470, 550, 630, 710):
        rect(0, ty, W, 4, TILE_LINE)
    # floor planks
    rect(0, 800, W, 224, WOOD_LIGHT)
    for fy in range(848, 1024, 48):
        rect(0, fy, W, 4, WOOD)
    for fx in range(60, W, 210):
        rect(fx, 800, 4, 224, WOOD)

    # --- arched window, left
    rrect(52, 78, 248, 330, 110, WOOD_DARK)
    rrect(68, 94, 216, 298, 96, SKY)
    ellipse(128, 168, 40, 40, SUN)
    ellipse(128, 168, 54, 54, SUN, alpha=0.25)
    ellipse(150, 360, 150, 62, LEAF)          # hills
    ellipse(268, 378, 120, 52, (90, 170, 96))
    ellipse(222, 150, 46, 20, WHITE)          # cloud
    ellipse(252, 138, 34, 17, WHITE)
    rect(168, 94, 8, 298, WOOD_DARK)          # mullions
    rect(68, 238, 216, 8, WOOD_DARK)
    rrect(40, 398, 272, 22, 10, WOOD)         # sill
    ellipse(110, 392, 26, 14, CORAL)          # herb pot on sill
    for dx, dy in ((-14, -26), (0, -36), (14, -26)):
        line(110, 388, 110 + dx, 388 + dy, 7, LEAF)
        ellipse(110 + dx, 384 + dy, 11, 11, LEAF)

    # --- shelves with jars, right (no labels: plain colour bands)
    for sy in (168, 292):
        rrect(724, sy, 262, 16, 7, WOOD)
        rect(748, sy + 16, 12, 26, WOOD_DARK)
        rect(950, sy + 16, 12, 26, WOOD_DARK)
    jars = [(762, 168, 44, 74, CORAL), (824, 168, 52, 92, TEAL),
            (894, 168, 44, 66, GOLD), (762, 292, 50, 84, TEAL),
            (830, 292, 44, 70, PINK), (892, 292, 52, 90, CORAL)]
    for jx, base, jw, jh, jc in jars:
        rrect(jx - jw // 2, base - jh, jw, jh, 12, (255, 250, 238))
        rrect(jx - jw // 2 + 5, base - jh + 26, jw - 10, jh - 32, 9, jc)
        rrect(jx - jw // 2 - 3, base - jh - 13, jw + 6, 16, 7, WOOD_DARK)
        ellipse(jx - jw // 4, base - jh + 40, 5, 16, WHITE, alpha=0.55)

    # --- hanging utensils, top centre-left / right of window
    line(356, 60, 356, 118, 6, WOOD_DARK)
    ellipse(356, 148, 24, 34, SILVER)         # ladle
    ellipse(356, 146, 16, 25, SILVER_DK)
    line(668, 60, 668, 112, 6, WOOD_DARK)
    rrect(648, 112, 40, 58, 14, CORAL)        # spatula
    rect(662, 122, 5, 38, CORAL_DARK)
    rect(673, 122, 5, 38, CORAL_DARK)

    # --- oven, left, warm window glow
    rrect(44, 600, 232, 300, 26, TEAL_DARK)
    rrect(58, 614, 204, 272, 20, TEAL)
    for kx in (92, 150, 208):
        ellipse(kx, 648, 17, 17, CREAM)
        line(kx, 648, kx + 9, 638, 5, INK)
    rrect(78, 686, 164, 150, 18, INK)
    rrect(90, 698, 140, 126, 14, (255, 166, 88))
    ellipse(160, 782, 52, 30, CRUST)          # mini loaf inside
    ellipse(160, 770, 40, 20, CRUST_LITE)
    rrect(78, 672, 164, 14, 7, SILVER_DK)     # handle

    # --- side counter, right, with mixing bowl and eggs
    rrect(756, 716, 238, 26, 10, WOOD)
    rect(776, 742, 200, 158, WOOD_DARK)
    rect(776, 742, 200, 12, WOOD)
    ellipse(876, 712, 74, 30, CORAL)          # bowl
    ellipse(876, 700, 74, 22, CORAL_DARK)
    ellipse(876, 698, 62, 17, CREAM)          # batter
    for ex, ey in ((838, 690), (876, 682), (914, 690)):
        ellipse(ex, ey, 17, 21, WHITE)
        ellipse(ex - 5, ey - 7, 5, 7, (255, 246, 226))
    line(806, 742, 770, 660, 10, WOOD_LIGHT)  # spoon leaning
    ellipse(768, 650, 15, 20, WOOD_LIGHT)


def draw_props_front():
    # flour sack, bottom left (wheat emblem, no text)
    poly([(96, 900), (196, 900), (214, 1006), (78, 1006)], (244, 230, 200))
    poly([(96, 900), (196, 900), (202, 938), (90, 938)], (226, 206, 168))
    ellipse(146, 892, 52, 18, WHITE)          # flour mound
    line(146, 986, 146, 946, 6, WHEAT)
    for k in range(3):
        gy = 952 + k * 12
        ellipse(134, gy, 10, 6, WHEAT)
        ellipse(158, gy, 10, 6, WHEAT)
    # rolling pin on floor, bottom right
    rot_ellipse(862, 966, 96, 24, -8, WOOD_LIGHT)
    line(752, 982, 792, 976, 15, WOOD_DARK)
    line(932, 954, 972, 948, 15, WOOD_DARK)
    # scattered flour + wheat sprigs
    rng = random.Random(11)
    for _ in range(46):
        ellipse(rng.uniform(300, 724), rng.uniform(918, 1006),
                rng.uniform(3, 9), rng.uniform(2, 5), WHITE, alpha=0.8)


def draw_robot():
    cx = 512
    # soft ground shadow
    ellipse(cx + 10, 972, 210, 30, (120, 70, 40), alpha=0.35)

    # legs: left planted, right kicked back in a waiter's flourish
    line(468, 828, 462, 930, 40, TEAL_DARK)
    line(468, 828, 462, 930, 28, MINT)
    line(562, 828, 656, 896, 40, TEAL_DARK)
    line(562, 828, 656, 896, 28, MINT)
    ellipse(452, 946, 56, 24, CORAL_DARK)     # shoes
    ellipse(452, 940, 56, 24, CORAL)
    ellipse(430, 932, 20, 9, WHITE, alpha=0.5)
    rot_ellipse(684, 900, 56, 24, -32, CORAL_DARK)
    rot_ellipse(684, 894, 56, 24, -32, CORAL)

    # raised arms (behind tray): shoulder -> elbow -> hand under tray
    for sx, ex, hx in ((416, 344, 428), (608, 680, 596)):
        line(sx, 668, ex, 536, 46, TEAL_DARK)
        line(sx, 668, ex, 536, 33, MINT)
        line(ex, 536, hx, 404, 46, TEAL_DARK)
        line(ex, 536, hx, 404, 33, MINT)
        ellipse(ex, 536, 27, 27, TEAL)        # elbow joint
        ellipse(ex, 536, 12, 12, MINT_LIGHT)

    # body
    rrect(396, 640, 232, 216, 64, TEAL_DARK)
    rrect(404, 648, 216, 200, 58, MINT)
    ellipse(cx, 762, 74, 66, CREAM)           # belly panel
    heart(cx, 752, 34, CORAL)
    for bx in (448, 512, 576):
        ellipse(bx, 676, 9, 9, GOLD)
    # flour handprints / dusting on body
    for fx, fy, fr in ((438, 716, 15), (592, 806, 18), (452, 822, 11),
                       (586, 700, 10)):
        ellipse(fx, fy, fr, fr * 0.7, WHITE, alpha=0.75)

    # ears / side bolts
    for ex in (358, 666):
        ellipse(ex, 548, 30, 30, TEAL_DARK)
        ellipse(ex, 548, 22, 22, CORAL)
        ellipse(ex, 548, 9, 9, GOLD)

    # head
    ellipse(cx, 548, 158, 132, TEAL_DARK)
    ellipse(cx, 544, 150, 125, MINT)
    ellipse(cx - 62, 462, 62, 34, MINT_LIGHT, alpha=0.8)   # dome shine
    ellipse(cx, 556, 122, 98, CREAM)          # face screen
    # flour smudges on dome
    for fx, fy, fr in ((428, 470, 17), (606, 486, 13), (452, 442, 10)):
        ellipse(fx, fy, fr, fr * 0.65, WHITE, alpha=0.85)

    # raised brows
    polyline([(430, 500), (458, 488), (486, 498)], 9, TEAL_DARK)
    polyline([(538, 498), (566, 488), (594, 500)], 9, TEAL_DARK)
    # big eyes looking UP at the loaf
    for ex in (462, 562):
        ellipse(ex, 534, 31, 38, WHITE)
        ellipse(ex, 522, 19, 24, INK)         # pupil high = looking up
        ellipse(ex - 7, 512, 7, 7, WHITE)
        ellipse(ex + 6, 532, 4, 4, WHITE)
    # rosy cheeks
    ellipse(424, 592, 26, 16, PINK, alpha=0.9)
    ellipse(600, 592, 26, 16, PINK, alpha=0.9)
    # open proud smile
    ellipse(cx, 600, 34, 27, INK)
    ellipse(cx, 588, 36, 18, CREAM)          # carve top -> crescent mouth
    ellipse(cx, 612, 19, 11, CORAL)          # tongue
    ellipse(cx - 40, 578, 7, 7, TEAL_DARK)    # smile dimples
    ellipse(cx + 40, 578, 7, 7, TEAL_DARK)


def draw_loaf_and_tray():
    # steam curls rising either side of the loaf
    for sx, phase in ((268, 0.0), (756, 1.6)):
        pts = [(sx + 26 * math.sin(phase + t * 2.4), 300 - t * 150)
               for t in (i / 14 for i in range(15))]
        polyline(pts, 15, WHITE)
        polyline(pts, 7, (240, 248, 250))

    # the too-small tray, held overhead (rim peeking out past the loaf)
    ellipse(512, 396, 222, 32, SILVER_DK)
    ellipse(512, 388, 222, 32, SILVER)
    ellipse(512, 384, 192, 23, (232, 240, 246))
    # hands gripping under the tray rim
    for hx in (428, 596):
        ellipse(hx, 406, 30, 22, TEAL_DARK)
        ellipse(hx, 402, 26, 19, MINT)
        for f in (-14, 0, 14):
            ellipse(hx + f, 390, 8, 12, MINT)

    # giant lopsided sourdough: tall and round, tilted, dwarfing the tray.
    # A darker under-bulge on the low side sells the lopsided sag.
    rot_ellipse(540, 262, 252, 138, -7, CRUST_DARK)
    rot_ellipse(512, 238, 272, 162, -7, CRUST_DARK)
    rot_ellipse(512, 230, 266, 157, -7, CRUST)
    rot_ellipse(470, 182, 196, 104, -7, CRUST_LITE)
    rot_ellipse(438, 156, 112, 52, -7, (248, 198, 122))
    # flour dusting on crust
    rng = random.Random(7)
    for _ in range(30):
        a = rng.uniform(0, math.tau)
        rr = math.sqrt(rng.uniform(0, 0.72))
        ellipse(512 + 246 * rr * math.cos(a), 228 + 138 * rr * math.sin(a),
                rng.uniform(4, 13), rng.uniform(3, 7), WHITE, alpha=0.5)
    # scoring: three bold diagonal leaf slashes, unmistakably bread
    for sx, sy in ((378, 252), (492, 214), (606, 182)):
        rot_ellipse(sx, sy + 5, 58, 15, -26, CRUST_DARK)
        rot_ellipse(sx, sy, 58, 15, -26, SCORE)
        rot_ellipse(sx - 8, sy - 3, 38, 8, -26, (255, 244, 210))

    # chef hat ON THE LOAF, tilted jauntily
    hx, hy = 596, 118
    for px, py, pr in ((-58, 6, 44), (0, -26, 56), (58, 4, 46),
                       (-30, -14, 46), (32, -16, 48)):
        ellipse(hx + px, hy + py, pr, pr * 0.88, (226, 234, 240))
    for px, py, pr in ((-58, 0, 42), (0, -32, 54), (58, -2, 44),
                       (-30, -20, 44), (32, -22, 46)):
        ellipse(hx + px, hy + py, pr, pr * 0.88, WHITE)
    poly([(hx - 78, hy + 26), (hx + 84, hy + 12), (hx + 88, hy + 52),
          (hx - 74, hy + 66)], WHITE)         # hat band, tilted
    poly([(hx - 78, hy + 26), (hx + 84, hy + 12), (hx + 86, hy + 28),
          (hx - 76, hy + 42)], (226, 234, 240))

    # celebration sparkles + flour puffs
    for sx, sy, sr in ((196, 150, 30), (828, 128, 34), (238, 330, 22),
                       (792, 318, 24), (512, 52, 20), (140, 262, 18),
                       (884, 238, 19)):
        sparkle(sx, sy, sr)
    for fx, fy, fr in ((330, 404, 20), (694, 404, 20), (392, 430, 13),
                       (632, 430, 13)):
        ellipse(fx, fy, fr, fr * 0.7, WHITE, alpha=0.85)


def render():
    draw_kitchen()
    draw_robot()
    draw_loaf_and_tray()
    draw_props_front()


# ---------------------------------------------------------------- PNG output
def downscale():
    out = bytearray(W * H * 3)
    for y in range(H):
        row0 = (2 * y) * IW * 3
        row1 = (2 * y + 1) * IW * 3
        orow = y * W * 3
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            o = orow + 3 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4]
                          + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5]
                          + buf[i1 + 2] + buf[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    render()
    write_png(os.path.join(out_dir, "entry.png"), downscale())


if __name__ == "__main__":
    main()
