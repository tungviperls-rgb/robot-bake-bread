"""A tiny kitchen robot hugging its gloriously lopsided sourdough.

One clear comic idea: the loaf came out far bigger and far more lopsided
than planned, and the little robot could not be prouder. It presses its
flour-dusted cheek against the crust, eyes squeezed shut in bliss, chef
hat slipping sideways, tiny arms stretched as far around the loaf as
they will reach -- which is not very far. The loaf leans at a precarious
angle; the robot notices none of it.

Pure standard library. Drawn at 2048x2048 with the bundled stdlib_draw
toolkit and downsampled to the required 1024x1024 entry.png.
Deterministic: no random module, only seeded LCG speckle.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_draw as sd

W = H = 2048

# --- palette -------------------------------------------------------------
CREAM = (255, 243, 222)
WALL_TOP = (255, 236, 205)
WALL_BOT = (247, 205, 164)
TILE = (238, 190, 150)
WOOD_TOP = (196, 132, 82)
WOOD_BOT = (140, 84, 48)
WOOD_DARK = (110, 62, 34)
TEAL = (64, 168, 160)
TEAL_DARK = (38, 118, 114)
TEAL_LIGHT = (140, 216, 205)
MINT = (196, 238, 226)
SCREEN = (34, 44, 66)
SCREEN_EDGE = (20, 28, 46)
EYE = (140, 240, 230)
PINK = (255, 150, 150)
RED = (214, 74, 64)
RED_DARK = (168, 48, 44)
CRUST = (196, 120, 52)
CRUST_LIGHT = (232, 164, 86)
CRUST_DARK = (146, 82, 36)
CRUST_EDGE = (116, 62, 28)
SCORE = (250, 226, 182)
FLOUR = (255, 252, 244)
GOLD = (244, 196, 92)


def heart(cv, cx, cy, s, color):
    cv.ellipse(cx - s // 2, cy - s // 3, s // 2, s // 2, color)
    cv.ellipse(cx + s // 2, cy - s // 3, s // 2, s // 2, color)
    cv.polygon([(cx - s, cy - s // 4), (cx + s, cy - s // 4),
                (cx, cy + s)], color)


def jar(cv, x, y, w, h, fill, lid):
    cv.rounded_rect(x, y, x + w, y + h, 18, fill, outline=(120, 84, 52), ow=5)
    cv.rounded_rect(x - 6, y - 26, x + w + 6, y + 4, 12, lid)
    cv.ellipse(x + w // 3, y + h // 3, 12, 26, sd.tint(fill, 0.45))


def wheat(cv, x, y, lean):
    sd.bezier(cv, (x, y), (x + lean // 3, y - 120), (x + lean * 2 // 3, y - 220),
              (x + lean, y - 320), (198, 150, 70), 9)
    for i in range(7):
        t = i / 6.0
        gx = x + lean * t
        gy = y - 320 * t - 10
        cv.rotated_ellipse(int(gx - 26), int(gy), 34, 15, -38, GOLD)
        cv.rotated_ellipse(int(gx + 26), int(gy - 14), 34, 15, 38,
                           (232, 176, 76))


def steam(cv, x, y, s):
    sd.bezier(cv, (x, y), (x - s, y - 90), (x + s, y - 180),
              (x - s // 2, y - 280), (255, 250, 238), 26)
    sd.bezier(cv, (x, y), (x - s, y - 90), (x + s, y - 180),
              (x - s // 2, y - 280), (255, 255, 250), 13)


def background(cv):
    # warm kitchen wall + soft morning glow behind the pair
    sd.vgrad(cv, 0, 0, W, 1480, [(0.0, WALL_TOP), (0.65, (252, 220, 182)),
                                 (1.0, WALL_BOT)])
    wall = [(0.0, WALL_TOP), (0.65, (252, 220, 182)), (1.0, WALL_BOT)]
    sd.radial_glow(cv, 1024, 900, 900, 780, (255, 248, 224),
                   lambda y: sd.vgrad_color(wall, y, 0, 1480),
                   inner=0.25, outer=1.0)
    # subtle wall tiles, lower half only so the hero area stays clean
    for ty in range(1080, 1480, 100):
        cv.rect(0, ty, W, ty + 5, TILE)
    for row, ty in enumerate(range(1080, 1480, 100)):
        off = 110 if row % 2 else 0
        for tx in range(off, W, 220):
            cv.rect(tx, ty, tx + 5, ty + 100, TILE)

    # bunting across the top
    cols = [RED, GOLD, TEAL, PINK, (150, 190, 235)]
    sd.bezier(cv, (-20, 60), (650, 210), (1400, 210), (2070, 50),
              (150, 100, 66), 7)
    for i in range(11):
        t = i / 10.0
        x = -20 + 2090 * t
        y = 60 + 300 * t * (1 - t) * 1.55 - 10 * t
        cv.polygon([(x - 52, y), (x + 52, y + 4), (x, y + 118)],
                   cols[i % len(cols)])

    # arched window, left, morning light
    cv.rounded_rect(96, 210, 520, 800, 90, (255, 252, 240),
                    outline=TEAL_DARK, ow=16)
    sd.vgrad(cv, 130, 244, 486, 766, [(0.0, (168, 220, 245)),
                                      (0.7, (255, 240, 196)),
                                      (1.0, (255, 226, 170))])
    cv.ellipse(400, 360, 62, 62, (255, 214, 92))
    sd.cloud(cv, 250, 380, 34, (255, 255, 252), (214, 232, 240))
    cv.ellipse(210, 800, 260, 130, (150, 205, 140))
    cv.ellipse(470, 820, 240, 120, (120, 190, 125))
    cv.rect(296, 244, 320, 766, TEAL_DARK)
    cv.rect(130, 492, 486, 516, TEAL_DARK)
    # gingham curtains
    for cx0 in (96, 430):
        cv.rounded_rect(cx0, 210, cx0 + 90, 560, 30, (250, 240, 228))
        for gy in range(240, 560, 56):
            cv.rect(cx0, gy, cx0 + 90, gy + 26, (240, 170, 160))
        for gx in range(cx0 + 14, cx0 + 90, 30):
            cv.rect(gx, 210, gx + 13, 560, (240, 170, 160))
    cv.rounded_rect(80, 790, 536, 830, 16, WOOD_TOP, outline=WOOD_DARK, ow=5)
    # tiny plant on the sill
    cv.polygon([(250, 790), (330, 790), (316, 716), (264, 716)], RED)
    for dx, dy, a in ((-38, -70, -40), (0, -96, 0), (38, -70, 40)):
        cv.rotated_ellipse(290 + dx, 716 + dy, 52, 22, a, (86, 170, 96))

    # recipe card pinned on the wall (lines + heart, no fake text)
    cv.rounded_rect(590, 250, 830, 540, 14, (255, 252, 244),
                    outline=(190, 150, 110), ow=5)
    cv.ellipse(710, 282, 17, 17, RED)
    heart(cv, 710, 360, 44, RED)
    for i, lw in enumerate((180, 150, 170, 110)):
        cv.rounded_rect(630, 430 + i * 30, 630 + lw, 442 + i * 30, 6,
                        (198, 172, 140))

    # shelf with jars + plant, top right
    cv.rounded_rect(1400, 470, 2010, 512, 14, WOOD_TOP,
                    outline=WOOD_DARK, ow=5)
    jar(cv, 1440, 350, 104, 120, (250, 244, 230), RED)
    jar(cv, 1580, 318, 118, 152, (246, 214, 150), TEAL_DARK)
    jar(cv, 1736, 362, 96, 108, (238, 190, 130), GOLD)
    cv.polygon([(1900, 470), (1986, 470), (1972, 396), (1914, 396)], TEAL)
    for dx, dy, a in ((-44, -66, -42), (0, -92, 0), (44, -66, 42)):
        cv.rotated_ellipse(1943 + dx, 396 + dy, 56, 23, a, (86, 170, 96))

    # hanging utensils, far right
    cv.rect(1968, 560, 1980, 700, (150, 104, 66))
    cv.ellipse(1974, 748, 44, 58, (206, 214, 220), outline=(140, 152, 160), ow=6)
    cv.rect(1860, 560, 1872, 690, (150, 104, 66))
    cv.rounded_rect(1828, 690, 1904, 800, 20, (206, 214, 220),
                    outline=(140, 152, 160), ow=6)
    for sx in (1848, 1866, 1884):
        cv.rect(sx, 712, sx + 7, 778, (150, 162, 170))

    # oven peeking in at the right edge, warm glow inside
    cv.rounded_rect(1760, 980, 2060, 1500, 36, (96, 104, 118),
                    outline=(58, 64, 78), ow=8)
    cv.rounded_rect(1806, 1080, 2020, 1360, 28, (74, 44, 30))
    sd.radial_glow(cv, 1913, 1240, 130, 150, (255, 168, 72),
                   lambda y: (74, 44, 30), inner=0.2, outer=1.0)
    cv.rounded_rect(1806, 1018, 2020, 1048, 14, (170, 180, 190))
    for kx in (1840, 1913, 1986):
        cv.ellipse(kx, 1408, 26, 26, (52, 58, 70))
        cv.ellipse(kx, 1408, 10, 10, GOLD)

    # wooden counter the pair stands on
    sd.vgrad(cv, 0, 1480, W, H, [(0.0, WOOD_TOP), (0.12, (178, 114, 68)),
                                 (1.0, WOOD_BOT)])
    cv.rect(0, 1480, W, 1502, sd.tint(WOOD_TOP, 0.35))
    rng = sd.LCG(4242)
    for _ in range(46):  # wood grain strokes
        gy = rng.randint(1540, 2010)
        gx = rng.randint(0, 1700)
        gl = rng.randint(140, 420)
        cv.thick_line(gx, gy, gx + gl, gy + rng.randint(-6, 6),
                      sd.shade(WOOD_TOP, 0.82), 5)
    for py in (1660, 1840):
        cv.rect(0, py, W, py + 6, WOOD_DARK)


def props(cv):
    counter = [(0.0, WOOD_TOP), (0.12, (178, 114, 68)), (1.0, WOOD_BOT)]
    base = lambda y: sd.vgrad_color(counter, y, 1480, H)

    # flour sack, left foreground, spilling a little
    sd.soft_shadow(cv, 300, 1760, 230, 44, 16, 14, (90, 50, 26), 0.35, base)
    cv.rounded_rect(140, 1330, 470, 1780, 60, (244, 228, 196),
                    outline=(186, 152, 104), ow=7)
    cv.rounded_rect(140, 1330, 470, 1448, 50, (232, 210, 172))
    cv.ellipse(305, 1352, 150, 44, FLOUR)
    cv.ellipse(268, 1336, 74, 34, (255, 255, 252))
    wheat(cv, 305, 1690, 0)
    cv.rounded_rect(212, 1506, 398, 1534, 12, (198, 156, 104))
    cv.ellipse(520, 1796, 130, 30, FLOUR)
    cv.ellipse(452, 1772, 66, 24, FLOUR)

    # bowl of eggs beside the sack
    sd.soft_shadow(cv, 620, 1868, 170, 34, 12, 10, (90, 50, 26), 0.32, base)
    for ex, ey in ((548, 1768), (620, 1744), (692, 1768)):
        cv.ellipse(ex, ey, 52, 64, (255, 244, 226), outline=(206, 178, 140), ow=5)
    cv.polygon([(462, 1796), (778, 1796), (706, 1908), (534, 1908)], TEAL)
    cv.ellipse(620, 1796, 158, 34, TEAL_LIGHT)
    cv.ellipse(620, 1796, 128, 24, TEAL_DARK)

    # rolling pin, front right, dusted with flour
    sd.soft_shadow(cv, 1620, 1936, 380, 36, 14, 12, (90, 50, 26), 0.3, base)
    cv.thick_line(1240, 1888, 1360, 1912, (170, 112, 64), 44)
    cv.thick_line(1880, 1912, 2000, 1888, (170, 112, 64), 44)
    cv.rounded_rect(1340, 1846, 1900, 1954, 52, (226, 178, 120),
                    outline=(166, 112, 62), ow=6)
    for fx in (1440, 1580, 1740):
        cv.ellipse(fx, 1886, 62, 20, FLOUR)

    # scattered flour + a few wheat grains on the counter
    rng = sd.LCG(9182)
    for _ in range(60):
        x = rng.randint(560, 1760)
        y = rng.randint(1560, 1990)
        r = rng.randint(4, 15)
        cv.ellipse(x, y, r, max(2, r // 3), FLOUR)


def loaf(cv):
    # big soft shadow under the loaf on the counter
    counter = [(0.0, WOOD_TOP), (0.12, (178, 114, 68)), (1.0, WOOD_BOT)]
    sd.soft_shadow(cv, 1340, 1560, 520, 70, 26, 20, (90, 50, 26), 0.38,
                   lambda y: sd.vgrad_color(counter, y, 1480, H))

    # the gloriously lopsided loaf: main body leaning, one huge bulge
    # high on the right, a sagging smaller lobe low on the left
    cv.rotated_ellipse(1330, 1040, 540, 440, -15, CRUST,
                       outline=CRUST_EDGE, ow=12)
    cv.ellipse(1560, 740, 318, 252, CRUST, outline=CRUST_EDGE, ow=12)
    cv.ellipse(1010, 1300, 250, 196, CRUST, outline=CRUST_EDGE, ow=12)
    # repaint interiors so the outlines only show on the outer silhouette
    cv.rotated_ellipse(1330, 1040, 528, 428, -15, CRUST)
    cv.ellipse(1560, 740, 306, 240, CRUST)
    cv.ellipse(1010, 1300, 238, 184, CRUST)

    # baked shading in soft steps: pale crown melting through gold
    # into a deep toasted base, no single hard band across the belly
    cv.rotated_ellipse(1400, 880, 470, 330, -15, CRUST_LIGHT)
    cv.ellipse(1560, 700, 262, 196, CRUST_LIGHT)
    for i in range(7):
        t = i / 6.0
        cv.rotated_ellipse(1336 - i * 6, 1130 + i * 44, 508 - i * 14,
                           322 - i * 20, -15,
                           sd.mix((222, 152, 78), CRUST_DARK, t))
    cv.ellipse(1010, 1346, 214, 138, (186, 112, 50))
    cv.ellipse(1004, 1396, 188, 108, (164, 94, 42))
    # warm highlight sweeping over the bulge
    cv.rotated_ellipse(1500, 660, 210, 110, -24, (246, 196, 120))
    cv.rotated_ellipse(1180, 820, 240, 120, -20, (240, 186, 110))
    # one proud "ear" flap where the crust tore open, high on the bulge:
    # the lopsided detail that makes this loaf unmistakably homemade
    cv.rotated_ellipse(1706, 548, 150, 52, -34, CRUST_EDGE)
    cv.rotated_ellipse(1700, 540, 140, 44, -34, (238, 178, 104))
    cv.rotated_ellipse(1692, 532, 104, 28, -34, SCORE)

    # sourdough scoring: three pale slashes that opened in the oven
    for sx, sy, a in ((1180, 760, -32), (1420, 660, -32), (1640, 620, -30)):
        cv.rotated_ellipse(sx, sy, 150, 40, a, SCORE)
        cv.rotated_ellipse(sx, sy, 108, 22, a, (255, 240, 208))
        cv.rotated_ellipse(sx + 8, sy + 26, 130, 16, a, CRUST_DARK)
    cv.rotated_ellipse(1020, 1120, 104, 30, -28, SCORE)
    cv.rotated_ellipse(1020, 1120, 72, 16, -28, (255, 240, 208))

    # flour dusting + crust speckles
    rng = sd.LCG(5150)
    for _ in range(130):
        x = rng.randint(920, 1840)
        y = rng.randint(520, 1180)
        r = rng.randint(3, 11)
        cv.ellipse(x, y, r, max(2, r // 2), FLOUR)
    sd.speckle(cv, 860, 500, 1900, 1500, 2600,
               [(214, 140, 70), (170, 98, 44), (238, 178, 104)],
               seed=314, rmin=2, rmax=5)

    # proud steam curls
    steam(cv, 1240, 560, 60)
    steam(cv, 1560, 470, 74)
    steam(cv, 1780, 580, 52)


def robot(cv):
    counter = [(0.0, WOOD_TOP), (0.12, (178, 114, 68)), (1.0, WOOD_BOT)]
    sd.soft_shadow(cv, 700, 1610, 300, 52, 20, 16, (90, 50, 26), 0.38,
                   lambda y: sd.vgrad_color(counter, y, 1480, H))

    # legs: one flat, one up on tiptoe with the effort of the hug
    cv.thick_line(610, 1420, 596, 1560, TEAL_DARK, 74)
    cv.thick_line(790, 1420, 838, 1530, TEAL_DARK, 74)
    cv.rounded_rect(492, 1540, 700, 1620, 38, RED, outline=RED_DARK, ow=6)
    cv.ellipse(596, 1580, 96, 40, RED)
    cv.rotated_ellipse(884, 1566, 108, 42, -32, RED, outline=RED_DARK, ow=6)
    cv.ellipse(560, 1562, 52, 18, sd.tint(RED, 0.4))

    # round little body in a cream apron
    cv.grad_ellipse(700, 1240, 268, 300, TEAL_LIGHT, TEAL,
                    outline=TEAL_DARK, ow=9)
    cv.polygon([(548, 1108), (852, 1108), (906, 1478), (494, 1478)],
               (255, 248, 232))
    cv.ellipse(700, 1480, 206, 44, (255, 248, 232))
    cv.rect(548, 1108, 852, 1146, RED)
    for gx in range(566, 852, 44):  # gingham trim on the apron bib
        cv.rect(gx, 1108, gx + 20, 1146, (240, 170, 160))
    heart(cv, 700, 1288, 62, RED)
    cv.rounded_rect(612, 1376, 788, 1464, 22, (250, 238, 216),
                    outline=(206, 178, 140), ow=5)
    cv.ellipse(700, 1046, 34, 34, GOLD, outline=(190, 140, 52), ow=5)
    # flour handprint smudged on the apron
    cv.ellipse(556, 1330, 40, 48, FLOUR)
    for fx, fy in ((522, 1272), (552, 1256), (584, 1264), (606, 1292)):
        cv.ellipse(fx, fy, 15, 26, FLOUR)

    # head: mint enamel shell, dark screen face, cheek pressed to crust
    cv.ellipse(408, 800, 56, 86, TEAL, outline=TEAL_DARK, ow=7)   # ear knob
    cv.ellipse(408, 800, 26, 44, GOLD)
    cv.rounded_rect(420, 520, 980, 1060, 190, MINT, outline=TEAL_DARK, ow=10)
    cv.rounded_rect(420, 520, 980, 700, 190, sd.tint(MINT, 0.35))
    cv.rounded_rect(496, 606, 904, 984, 150, SCREEN, outline=SCREEN_EDGE, ow=8)
    # screen sheen
    cv.rotated_ellipse(620, 700, 150, 56, -24, (62, 80, 112))

    # blissful closed eyes (happy arcs), tiny open smile, rosy cheeks
    cv.arc(612, 806, 66, 52, 195, 345, EYE, 30)
    cv.arc(800, 806, 66, 52, 195, 345, EYE, 30)
    cv.ellipse(706, 902, 44, 52, (255, 214, 170))
    cv.ellipse(706, 884, 44, 34, SCREEN)
    cv.ellipse(706, 924, 28, 20, PINK)
    sd.radial_glow(cv, 548, 884, 74, 52, (255, 140, 140),
                   lambda y: SCREEN, inner=0.3, outer=1.0)
    sd.radial_glow(cv, 866, 884, 74, 52, (255, 140, 140),
                   lambda y: SCREEN, inner=0.3, outer=1.0)

    # flour dusted all over: forehead smudge, cheek patch, nose dot
    cv.ellipse(560, 640, 92, 44, FLOUR)
    cv.ellipse(640, 616, 60, 34, (255, 255, 252))
    cv.ellipse(880, 700, 54, 74, FLOUR)
    cv.ellipse(706, 848, 17, 13, FLOUR)
    rng = sd.LCG(777)
    for _ in range(70):
        x = rng.randint(440, 960)
        y = rng.randint(540, 1040)
        r = rng.randint(3, 9)
        cv.ellipse(x, y, r, r, FLOUR)

    # chef hat slipping sideways off the head, flour on its brim
    cv.rotated_ellipse(560, 452, 150, 108, -18, (255, 252, 246),
                       outline=(204, 196, 182), ow=7)
    cv.rotated_ellipse(712, 404, 168, 122, -10, (255, 252, 246),
                       outline=(204, 196, 182), ow=7)
    cv.rotated_ellipse(862, 440, 138, 100, 6, (255, 252, 246),
                       outline=(204, 196, 182), ow=7)
    cv.rotated_ellipse(700, 470, 240, 120, -8, (255, 252, 246))
    cv.polygon([(462, 492), (940, 424), (952, 522), (474, 592)],
               (255, 250, 240))
    cv.polygon([(462, 492), (940, 424), (946, 472), (468, 542)],
               (238, 230, 214))
    cv.ellipse(600, 500, 70, 26, FLOUR)
    cv.ellipse(820, 452, 54, 20, FLOUR)

    # arms stretched around the loaf -- as far as they reach, no farther.
    # upper arm over the front of the crust, mitten hand splayed flat
    sd.bezier(cv, (880, 1120), (1060, 1010), (1180, 1000), (1306, 1064),
              TEAL_DARK, 86)
    sd.bezier(cv, (880, 1120), (1060, 1010), (1180, 1000), (1306, 1064),
              TEAL, 62)
    cv.ellipse(1346, 1084, 74, 62, MINT, outline=TEAL_DARK, ow=7)
    for fx, fy, a in ((1406, 1032, -30), (1428, 1080, 0), (1412, 1130, 32)):
        cv.rotated_ellipse(fx, fy, 44, 20, a, MINT, outline=TEAL_DARK, ow=5)
    cv.ellipse(1346, 1084, 44, 34, FLOUR)
    # lower arm hugging the sagging lobe
    sd.bezier(cv, (500, 1240), (640, 1400), (820, 1440), (982, 1396),
              TEAL_DARK, 82)
    sd.bezier(cv, (500, 1240), (640, 1400), (820, 1440), (982, 1396),
              TEAL, 58)
    cv.ellipse(1022, 1388, 68, 56, MINT, outline=TEAL_DARK, ow=7)
    for fx, fy, a in ((1080, 1346, -28), (1098, 1392, 2), (1082, 1438, 30)):
        cv.rotated_ellipse(fx, fy, 40, 18, a, MINT, outline=TEAL_DARK, ow=5)
    cv.ellipse(1022, 1388, 40, 30, FLOUR)


def finish(cv):
    # sparkles of pride around the pair
    for x, y, s in ((330, 980, 30), (1050, 420, 26), (1900, 900, 30),
                    (420, 1180, 22), (1760, 330, 22)):
        sd.sparkle(cv, x, y, s, (255, 214, 110))
    # warm vignette corners + paper grain over everything
    sd.speckle(cv, 0, 0, W, H, 9000,
               [(250, 232, 206), (238, 210, 178), (255, 248, 234)],
               seed=2026, rmin=1, rmax=3)


def main():
    cv = sd.Canvas(W, H, CREAM)
    background(cv)
    loaf(cv)
    robot(cv)
    props(cv)
    finish(cv)
    sd.save(cv, sd.output_path("entry.png"), 1024, 1024)


if __name__ == "__main__":
    main()
