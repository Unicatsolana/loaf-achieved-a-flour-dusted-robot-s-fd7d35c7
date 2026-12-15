#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot's first sourdough.

Draws one 1024x1024 PNG deterministically with PIL: a tiny earnest kitchen
robot, face and apron dusted white with flour, one glowing eye squinting
with pride, both arms hoisting a board whose hilariously lopsided sourdough
loaf leans and sags like it is about to slide off. Warm, uncluttered kitchen.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

S = 2            # supersample factor, downscaled at the end for smooth edges
W = H = 1024


def sc(v):
    return v * S


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, top, bottom, y0=0, y1=H):
    d = ImageDraw.Draw(img)
    for y in range(y0, y1):
        d.line([(0, y * S), (W * S, y * S)], fill=lerp(top, bottom, (y - y0) / max(1, y1 - y0)))


def smooth_closed(points, steps=14):
    """Catmull-Rom spline through points, closed."""
    out = []
    n = len(points)
    for i in range(n):
        p0, p1, p2, p3 = points[i - 1], points[i], points[(i + 1) % n], points[(i + 2) % n]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append((
                0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
                0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3),
            ))
    return out


def blob(d, points, fill, outline=None, width=1):
    d.polygon(pts(smooth_closed(points)), fill=fill, outline=outline, width=int(width * S))


def ell(d, box, fill=None, outline=None, width=1):
    d.ellipse([box[0] * S, box[1] * S, box[2] * S, box[3] * S],
              fill=fill, outline=outline, width=int(width * S))


def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle([box[0] * S, box[1] * S, box[2] * S, box[3] * S],
                        radius=rad * S, fill=fill, outline=outline, width=int(width * S))


def thick_line(d, points, fill, width):
    d.line(pts(points), fill=fill, width=int(width * S), joint="curve")
    r = width / 2
    for x, y in (points[0], points[-1]):
        ell(d, (x - r, y - r, x + r, y + r), fill=fill)


def arc_line(d, box, start, end, fill, width):
    d.arc([box[0] * S, box[1] * S, box[2] * S, box[3] * S], start, end,
          fill=fill, width=int(width * S))


def soft_shadow(img, box, alpha=90, blur=18):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ell(d, box, fill=(70, 35, 15, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * S)))


def glow(img, cx, cy, r, color, alpha=120):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    ell(d, (cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(r * 0.55 * S)))


def flour_puff(img, cx, cy, r, alpha=200):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rng = random.Random(int(cx * 7 + cy))
    for _ in range(9):
        ox, oy = rng.uniform(-r, r) * 0.7, rng.uniform(-r, r) * 0.45
        rr = r * rng.uniform(0.35, 0.7)
        ell(d, (cx + ox - rr, cy + oy - rr * 0.7, cx + ox + rr, cy + oy + rr * 0.7),
            fill=(255, 252, 244, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(6 * S)))


def draw_background(img):
    vgrad(img, (253, 232, 196), (248, 198, 148), 0, 800)
    d = ImageDraw.Draw(img, "RGBA")
    # arched window, left, morning glow
    glow(img, 205, 270, 240, (255, 236, 190), 110)
    d = ImageDraw.Draw(img, "RGBA")
    rrect(d, (88, 96, 322, 452), 110, fill=(255, 240, 205), outline=(196, 132, 84), width=10)
    d.line(pts([(205, 100), (205, 448)]), fill=(196, 132, 84), width=int(8 * S))
    d.line(pts([(92, 280), (318, 280)]), fill=(196, 132, 84), width=int(8 * S))
    ell(d, (118, 128, 196, 206), fill=(255, 214, 130))          # sun
    blob(d, [(104, 448), (150, 398), (212, 424), (258, 392), (306, 448)],
         fill=(244, 190, 140))                                   # distant hills
    d.line(pts([(205, 100), (205, 448)]), fill=(196, 132, 84), width=int(8 * S))
    d.line(pts([(92, 280), (318, 280)]), fill=(196, 132, 84), width=int(8 * S))
    # string lights across the top
    for i in range(9):
        x = 70 + i * 112
        y = 52 + 26 * math.sin(i / 8 * math.pi)
        if i:
            px, py = 70 + (i - 1) * 112, 52 + 26 * math.sin((i - 1) / 8 * math.pi)
            sag = [(px + (x - px) * t / 8,
                    py - 14 + (y - py) * t / 8 + 20 * math.sin(math.pi * t / 8))
                   for t in range(9)]
            d.line(pts(sag), fill=(176, 128, 88), width=int(3 * S))
        glow(img, x, y, 26, (255, 205, 120), 90)
        d = ImageDraw.Draw(img, "RGBA")
        ell(d, (x - 11, y - 11, x + 11, y + 11), fill=(255, 220, 150))
    # pale sage backsplash tiles behind the robot
    d.rectangle([0, 636 * S, W * S, 800 * S], fill=(214, 226, 204))
    for x in range(0, W + 1, 128):
        d.line(pts([(x, 636), (x, 800)]), fill=(188, 204, 178), width=int(4 * S))
    d.line(pts([(0, 718), (W, 718)]), fill=(188, 204, 178), width=int(4 * S))
    d.line(pts([(0, 636), (W, 636)]), fill=(196, 150, 104), width=int(6 * S))
    # hanging pan, right wall
    thick_line(d, [(902, 430), (902, 486)], (120, 96, 84), 12)
    ell(d, (846, 482, 958, 594), fill=(96, 104, 112), outline=(70, 78, 88), width=5)
    ell(d, (868, 504, 936, 572), fill=(128, 138, 148))
    # counter
    vgrad(img, (196, 128, 80), (158, 96, 56), 800, 1024)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 800 * S, W * S, 818 * S], fill=(222, 160, 104))
    for y in (872, 938):
        d.line(pts([(0, y), (W, y)]), fill=(140, 84, 48), width=int(4 * S))
    for x in (180, 520, 850):
        d.line(pts([(x, 818), (x - 30, 1024)]), fill=(140, 84, 48), width=int(3 * S))
    # rug under the robot
    ell(d, (268, 862, 764, 972), fill=(206, 110, 88))
    ell(d, (300, 878, 732, 956), fill=(222, 134, 102))
    ell(d, (348, 892, 684, 942), fill=(206, 110, 88))
    # tipped flour sack, left: the fight it lost, spilling white
    blob(d, [(96, 902), (104, 806), (150, 764), (216, 772), (244, 830),
             (232, 902)], fill=(232, 214, 182), outline=(186, 158, 116), width=4)
    blob(d, [(150, 764), (216, 772), (228, 806), (168, 812), (140, 792)],
         fill=(255, 252, 244))
    blob(d, [(158, 766), (176, 736), (196, 762), (210, 738), (218, 772)],
         fill=(232, 214, 182), outline=(186, 158, 116), width=3)   # cinched sack top
    ell(d, (138, 824, 202, 884), outline=(196, 120, 84), width=4)   # round label
    thick_line(d, [(170, 872), (170, 838)], (196, 120, 84), 5)      # wheat mark
    for dx, dy in [(-13, -16), (13, -16), (-13, -2), (13, -2)]:
        thick_line(d, [(170, 856 + dy), (170 + dx, 844 + dy)], (196, 120, 84), 5)
    flour_puff(img, 268, 904, 56)
    d = ImageDraw.Draw(img, "RGBA")
    # little herb pot, right
    blob(d, [(838, 852), (934, 852), (918, 922), (854, 922)],
         fill=(196, 106, 72), outline=(158, 80, 52), width=4)
    rrect(d, (830, 836, 942, 860), 8, fill=(210, 122, 84))
    for x, y in [(862, 796), (888, 776), (914, 798), (876, 818), (902, 820)]:
        ell(d, (x - 22, y - 16, x + 22, y + 16), fill=(110, 168, 104))


def draw_loaf(img):
    """Board tilted down to the right; loaf sagging off its low end."""
    d = ImageDraw.Draw(img, "RGBA")
    # wobble motion arcs near the drooping end
    for r, a0, a1 in [(86, -50, 30), (122, -45, 25)]:
        arc_line(d, (742 - r, 252 - r, 742 + r, 252 + r), a0, a1, (150, 92, 52, 170), 7)
    # board
    board = [(238, 252), (806, 318), (792, 356), (252, 292)]
    d.polygon(pts(board), fill=(196, 140, 88), outline=(146, 94, 54), width=int(5 * S))
    d.line(pts([(268, 274), (778, 336)]), fill=(172, 116, 70), width=int(4 * S))
    d.line(pts([(262, 288), (770, 350)]), fill=(172, 116, 70), width=int(3 * S))
    soft_shadow(img, (330, 262, 760, 330), alpha=70, blur=12)
    d = ImageDraw.Draw(img, "RGBA")
    # lopsided loaf: proud dome left, long sagging droop right
    loaf = [(330, 262), (320, 192), (374, 124), (472, 90), (580, 102),
            (682, 146), (752, 212), (788, 292), (772, 372), (706, 378),
            (672, 318), (640, 282), (540, 270), (452, 266)]
    blob(d, loaf, fill=(198, 124, 58), outline=(146, 82, 38), width=5)
    # golden top light
    blob(d, [(352, 210), (366, 150), (448, 112), (556, 118), (640, 152),
             (560, 196), (440, 208), (376, 224)], fill=(226, 158, 84))
    # darker baked underside of the long sagging droop, with a fold crease
    blob(d, [(672, 318), (706, 378), (772, 372), (788, 292), (744, 262), (692, 278)],
         fill=(172, 102, 46))
    thick_line(d, [(692, 286), (716, 330), (712, 366)], (146, 82, 38), 7)
    thick_line(d, [(736, 276), (756, 322), (748, 358)], (146, 82, 38), 6)
    # scoring slashes, cream, following the lean
    for x, y, ln in [(410, 158, 74), (500, 138, 84), (592, 150, 78), (668, 190, 62)]:
        thick_line(d, [(x - ln // 2, y + 16), (x, y), (x + ln // 2, y - 10)],
                   (250, 224, 182), 13)
    # flour dusting on the crust
    rng = random.Random(11)
    for _ in range(46):
        x, y = rng.uniform(350, 720), rng.uniform(112, 240)
        r = rng.uniform(3, 10)
        ell(d, (x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(255, 250, 238, 150))
    # steam curls, one curling into a small heart of pride
    for x, y0 in [(430, 84), (560, 74)]:
        pts_curl = [(x + 16 * math.sin(t / 9), y0 - t) for t in range(0, 52, 4)]
        thick_line(d, pts_curl, (255, 248, 236, 190), 9)
    hx, hy = 648, 66
    blob(d, [(hx, hy + 26), (hx - 26, hy), (hx - 14, hy - 20), (hx, hy - 8),
             (hx + 14, hy - 20), (hx + 26, hy)], fill=(255, 170, 150, 220))
    # crumbs escaping off the low end
    for x, y, r in [(796, 392, 9), (824, 448, 7), (788, 492, 6), (842, 520, 5)]:
        ell(d, (x - r, y - r, x + r, y + r), fill=(206, 142, 76))


def draw_robot(img):
    soft_shadow(img, (330, 856, 706, 922), alpha=110, blur=16)
    d = ImageDraw.Draw(img, "RGBA")
    mint, mint_dark, cream = (150, 205, 190), (96, 158, 148), (252, 244, 226)
    # arms first, reaching up to grip the board (left higher, right straining)
    thick_line(d, [(404, 640), (318, 470), (300, 292)], mint, 52)
    thick_line(d, [(626, 640), (716, 486), (736, 344)], mint, 52)
    for ex, ey in [(318, 470), (716, 486)]:                            # elbow joints
        ell(d, (ex - 24, ey - 24, ex + 24, ey + 24), fill=mint, outline=mint_dark, width=5)
        ell(d, (ex - 7, ey - 7, ex + 7, ey + 7), fill=mint_dark)
    # legs and feet: right foot on tiptoe, straining under the loaf
    thick_line(d, [(452, 824), (446, 878)], mint_dark, 44)
    thick_line(d, [(578, 824), (596, 862)], mint_dark, 44)
    ell(d, (392, 868, 502, 904), fill=(70, 110, 108))
    ell(d, (560, 850, 664, 886), fill=(70, 110, 108))
    # body: round enamel egg
    blob(d, [(512, 556), (626, 592), (656, 716), (612, 838), (512, 862),
             (412, 838), (368, 716), (398, 592)], fill=mint, outline=mint_dark, width=5)
    blob(d, [(430, 612), (512, 584), (580, 612), (520, 668), (448, 660)],
         fill=(178, 224, 208))                                          # body light
    # apron: terracotta so the white flour dusting reads, pocket + handprint
    apron = (216, 116, 84)
    blob(d, [(446, 612), (578, 612), (606, 760), (584, 846), (440, 846), (418, 760)],
         fill=apron, outline=(178, 88, 60), width=4)
    d.line(pts([(446, 612), (470, 566)]), fill=apron, width=int(16 * S))
    d.line(pts([(578, 612), (554, 566)]), fill=apron, width=int(16 * S))
    rrect(d, (472, 752, 552, 824), 14, outline=(250, 226, 196), width=4)
    rng = random.Random(7)
    for _ in range(16):                                                 # flour splodges
        x, y = rng.uniform(430, 596), rng.uniform(624, 838)
        if abs(x - 512) < 52 and 648 < y < 736:
            continue                                                    # keep handprint clear
        r = rng.uniform(7, 20)
        ell(d, (x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(255, 253, 248, 175))
    ell(d, (512 - 20, 700 - 23, 512 + 20, 700 + 23), fill=(255, 255, 255, 240))  # palm print
    for dx in (-28, -10, 8, 26):
        ell(d, (512 + dx - 7, 700 - 54, 512 + dx + 7, 700 - 14), fill=(255, 255, 255, 240))
    # neck ring
    rrect(d, (462, 540, 562, 580), 16, fill=mint_dark)
    # head: big rounded dome, tilted slightly toward the loaf
    blob(d, [(512, 322), (640, 356), (672, 452), (632, 548), (512, 576),
             (392, 548), (352, 452), (384, 356)], fill=(168, 216, 200),
         outline=mint_dark, width=5)
    blob(d, [(404, 386), (478, 348), (566, 360), (500, 414), (424, 420)],
         fill=(196, 234, 220))                                          # head light
    # ear caps
    ell(d, (330, 438, 380, 500), fill=(240, 176, 96), outline=(196, 132, 64), width=4)
    ell(d, (644, 438, 694, 500), fill=(240, 176, 96), outline=(196, 132, 64), width=4)
    # flour lost-the-fight dusting on the face: white cap and cheek smears
    blob(d, [(410, 368), (486, 334), (578, 348), (612, 386), (540, 398),
             (452, 396), (408, 392)], fill=(255, 253, 246, 235))
    for x, y, r in [(404, 486, 24), (624, 478, 21), (452, 540, 16), (586, 536, 15)]:
        ell(d, (x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(255, 253, 246, 150))
    # one big glowing eye, squinting with pride: amber iris under a lowered lid
    glow(img, 512, 438, 96, (255, 190, 90), 130)
    d = ImageDraw.Draw(img, "RGBA")
    ell(d, (512 - 78, 438 - 78, 512 + 78, 438 + 78), fill=(52, 60, 74),
        outline=(240, 176, 96), width=10)                               # eye housing
    ell(d, (512 - 52, 438 - 52, 512 + 52, 438 + 52), fill=(255, 186, 84))  # glowing iris
    ell(d, (512 - 20, 438 - 8, 512 + 20, 438 + 32), fill=(110, 58, 26))    # pupil, low
    ell(d, (512 - 38, 438 + 6, 512 - 16, 438 + 28), fill=(255, 244, 214))   # highlight
    # eyelid sweeping down over the top third: the proud squint
    blob(d, [(512 - 78, 438 - 10), (512 - 58, 438 - 80), (512 + 58, 438 - 80),
             (512 + 78, 438 - 10), (512 + 38, 438 - 16), (512, 438 - 22),
             (512 - 38, 438 - 16)], fill=(158, 208, 192))
    thick_line(d, [(512 - 72, 438 - 8), (512 - 36, 438 - 17), (512, 438 - 21),
                   (512 + 36, 438 - 17), (512 + 72, 438 - 8)], mint_dark, 6)
    # rosy cheek lights and a small proud open smile, clear of the eye
    ell(d, (392, 500, 452, 536), fill=(248, 150, 128, 210))
    ell(d, (572, 500, 632, 536), fill=(248, 150, 128, 210))
    blob(d, [(480, 528), (544, 528), (532, 564), (492, 564)], fill=(96, 52, 44))
    ell(d, (495, 548, 529, 564), fill=(232, 120, 110))                   # tongue
    # flour puffs at the feet and drifting specks
    flour_puff(img, 378, 898, 44)
    flour_puff(img, 656, 892, 40)
    flour_puff(img, 512, 916, 56, alpha=140)
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(23)
    for _ in range(70):
        x, y = rng.uniform(240, 800), rng.uniform(300, 860)
        r = rng.uniform(2, 5)
        ell(d, (x - r, y - r, x + r, y + r), fill=(255, 252, 244, 170))


def draw_hands(img):
    """Mitten hands gripping over the top edge of the board."""
    d = ImageDraw.Draw(img, "RGBA")
    mint, mint_dark = (150, 205, 190), (96, 158, 148)
    for x, y in [(302, 282), (734, 338)]:
        ell(d, (x - 36, y + 6, x + 36, y + 56), fill=mint, outline=mint_dark, width=4)
        for dx in (-21, 0, 21):   # fingers curled over the board's front face
            rrect(d, (x + dx - 10, y - 16, x + dx + 10, y + 30), 10, fill=mint,
                  outline=mint_dark, width=3)
        ell(d, (x - 15, y + 24, x + 17, y + 44), fill=(255, 253, 246, 200))  # floury palm


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "/output"
    img = Image.new("RGBA", (W * S, H * S), (250, 222, 178, 255))
    draw_background(img)
    glow(img, 512, 520, 430, (255, 226, 170), 70)   # warm halo behind the robot
    draw_robot(img)
    soft_shadow(img, (360, 306, 680, 372), alpha=55, blur=14)  # board shadow on head
    draw_loaf(img)
    draw_hands(img)
    # warm vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dv = ImageDraw.Draw(vig)
    dv.ellipse([-260 * S, -260 * S, (W + 260) * S, (H + 260) * S], fill=(0, 0, 0, 0))
    vig = vig.filter(ImageFilter.GaussianBlur(120 * S))
    dark = Image.new("RGBA", img.size, (92, 44, 20, 42))
    img.alpha_composite(Image.composite(dark, Image.new("RGBA", img.size, (0, 0, 0, 0)),
                                        vig.split()[3].point(lambda a: 255 - a)))
    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), optimize=True)


if __name__ == "__main__":
    main()
