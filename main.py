#!/usr/bin/env python3
"""Belly Trampoline: a frantic alarm clock bounces on a sleeping cat.

Pure standard library. Draws one 1024x1024 caption-free PNG with a tiny
scanline rasteriser (supersampled 2x, then box-downsampled) and writes it
to /output/entry.png when that directory exists, else ./entry.png.
"""
import hashlib
import math
import os
import struct
import zlib

EXPECTED_BYTES = 50923
EXPECTED_SHA256 = "e845a2528f8e40cb47231c443da7420c86dff3599f295dcf7eb8bcd5b4e604a2"

S = 2                      # supersampling factor
W = 1024 * S
buf = bytearray(W * W * 3)

INK = (34, 42, 66)
TEAL_TOP = (24, 62, 84)
TEAL_BOT = (46, 112, 118)
MOON = (250, 231, 160)
STAR = (255, 246, 205)
RUG = (94, 64, 118)
RUG_RING = (122, 88, 146)
ORANGE = (245, 146, 52)
ORANGE_D = (214, 108, 32)
CREAM = (255, 233, 196)
PINK = (244, 141, 151)
RED = (222, 56, 62)
RED_D = (178, 36, 46)
GOLD = (250, 190, 60)
FACE = (255, 248, 226)
WHITE = (255, 255, 255)
SKY = (140, 210, 230)
GREY = (150, 160, 175)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < W:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def span(y, x0, x1, c):
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def poly(pts, c):
    """Scanline polygon fill; pts in 1024-space."""
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(max(0, int(min(ys))), min(W - 1, int(max(ys)) + 1)):
        yc = y + 0.5
        xs = []
        for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1]):
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            span(y, int(math.ceil(a)), int(math.floor(b)), c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    if rot == 0.0:
        for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
            t = ((yy / S) - cy) / ry
            if abs(t) >= 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            span(yy, int((cx - dx) * S), int((cx + dx) * S), c)
    else:
        a = math.radians(rot)
        pts = []
        for k in range(72):
            t = 2 * math.pi * k / 72
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * math.cos(a) - ey * math.sin(a),
                        cy + ex * math.sin(a) + ey * math.cos(a)))
        poly(pts, c)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def ring(cx, cy, r, wdt, c, a0=0, a1=360):
    steps = max(8, int(r * math.radians(abs(a1 - a0)) / max(2.0, wdt / 3)))
    for k in range(steps + 1):
        t = math.radians(a0 + (a1 - a0) * k / steps)
        disc(cx + r * math.cos(t), cy + r * math.sin(t), wdt / 2, c)


def capsule(x0, y0, x1, y1, wdt, c):
    ang = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    dx, dy = math.cos(ang) * wdt / 2, math.sin(ang) * wdt / 2
    poly([(x0 + dx, y0 + dy), (x1 + dx, y1 + dy),
          (x1 - dx, y1 - dy), (x0 - dx, y0 - dy)], c)
    disc(x0, y0, wdt / 2, c)
    disc(x1, y1, wdt / 2, c)


def outlined_ellipse(cx, cy, rx, ry, c, rot=0.0, ow=7):
    ellipse(cx, cy, rx + ow, ry + ow, INK, rot)
    ellipse(cx, cy, rx, ry, c, rot)


def star(cx, cy, r, c):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], c)


def drop(cx, cy, r, c):
    poly([(cx, cy - r * 1.7), (cx + r * 0.85, cy + r * 0.35),
          (cx - r * 0.85, cy + r * 0.35)], c)
    disc(cx, cy + r * 0.35, r * 0.85, c)


def background():
    for y in range(W):
        t = y / W
        c = tuple(int(TEAL_TOP[i] + (TEAL_BOT[i] - TEAL_TOP[i]) * t)
                  for i in range(3))
        span(y, 0, W - 1, c)
    # window with moon, top-left, kept quiet so the gag owns the frame
    poly([(70, 60), (300, 60), (300, 330), (70, 330)], INK)
    poly([(86, 76), (284, 76), (284, 314), (86, 314)], (18, 44, 74))
    disc(225, 150, 46, MOON)
    disc(248, 136, 40, (18, 44, 74))
    for sx, sy, sr in [(125, 120, 10), (160, 215, 8), (120, 275, 9),
                       (255, 255, 8), (205, 285, 7)]:
        star(sx, sy, sr, STAR)
    capsule(185, 76, 185, 314, 10, INK)
    capsule(86, 195, 284, 195, 10, INK)
    for sx, sy, sr in [(880, 110, 12), (955, 210, 9), (760, 70, 8),
                       (640, 120, 7), (430, 80, 9)]:
        star(sx, sy, sr, STAR)
    # rug
    ellipse(512, 905, 470, 105, INK)
    ellipse(512, 898, 462, 98, RUG)
    ellipse(512, 898, 360, 70, RUG_RING)
    ellipse(512, 898, 258, 44, RUG)


def cat():
    # tail curling out bottom-right, tip twitching in a dream
    capsule(770, 800, 905, 845, 58, INK)
    capsule(770, 800, 905, 845, 44, ORANGE)
    capsule(905, 845, 945, 770, 52, INK)
    capsule(905, 845, 945, 770, 38, ORANGE)
    for tx, ty in [(845, 830), (905, 820), (938, 785)]:
        capsule(tx - 8, ty - 16, tx + 10, ty + 14, 13, ORANGE_D)
    # hind legs kicked up in bliss, left side
    capsule(300, 700, 185, 560, 104, INK)
    capsule(300, 700, 185, 560, 88, ORANGE)
    capsule(395, 745, 262, 540, 100, INK)
    capsule(395, 745, 262, 540, 84, ORANGE)
    for fx, fy in [(172, 540), (248, 512)]:
        outlined_ellipse(fx, fy, 56, 44, ORANGE, rot=-25)
        ellipse(fx - 6, fy + 8, 26, 18, PINK, rot=-25)
        for tx, ty in [(-38, -22), (-8, -34), (24, -28)]:
            disc(fx + tx, fy + ty, 12, PINK)
    # the great body, sprawled on its back
    outlined_ellipse(520, 690, 355, 215, ORANGE, rot=-4, ow=8)
    # stripes along the flank
    for sx, sy, ln in [(235, 640, 60), (265, 720, 66), (760, 640, 54)]:
        capsule(sx, sy - ln // 2, sx + 16, sy + ln // 2, 17, ORANGE_D)
    # cream belly, dented where the clock lands
    ellipse(500, 712, 238, 158, CREAM, rot=-4)
    ellipse(448, 612, 105, 26, (238, 204, 158), rot=-4)
    ring(448, 640, 150, 9, (238, 204, 158), 18, 162)   # belly wobble
    ring(448, 652, 196, 9, (242, 216, 176), 24, 156)
    # front paws flopped open, utterly unbothered
    capsule(665, 640, 745, 520, 82, INK)
    capsule(665, 640, 745, 520, 66, ORANGE)
    outlined_ellipse(758, 500, 48, 40, ORANGE, rot=20)
    ellipse(752, 508, 22, 15, PINK, rot=20)
    capsule(610, 770, 700, 845, 78, INK)
    capsule(610, 770, 700, 845, 62, ORANGE)
    outlined_ellipse(716, 858, 46, 36, ORANGE, rot=15)
    # pillow under the head
    poly([(648, 716), (606, 692), (622, 742)], INK)       # pillow corner tufts
    poly([(986, 706), (1016, 688), (1002, 738)], INK)
    outlined_ellipse(820, 736, 178, 58, (206, 196, 238), rot=-4, ow=7)
    ellipse(820, 728, 150, 40, (226, 219, 248), rot=-4)
    # head, sunk into the pillow, one ear flopped shut against the noise
    poly([(742, 478), (712, 382), (812, 430)], INK)
    poly([(750, 466), (730, 402), (796, 434)], ORANGE)
    poly([(758, 452), (744, 416), (782, 436)], PINK)
    outlined_ellipse(815, 565, 138, 122, ORANGE, ow=8)
    poly([(872, 452), (968, 512), (880, 540)], INK)      # flopped ear
    poly([(878, 468), (944, 510), (882, 526)], ORANGE_D)
    for sx in (772, 815, 858):                            # forehead stripes
        capsule(sx, 452, sx + 4, 492, 14, ORANGE_D)
    ellipse(838, 632, 74, 52, CREAM)                      # muzzle
    # closed, blissful eyes
    ring(762, 548, 30, 11, INK, 15, 165)
    ring(872, 548, 30, 11, INK, 15, 165)
    ellipse(735, 606, 26, 15, PINK)                       # rosy cheeks
    ellipse(918, 606, 26, 15, PINK)
    poly([(820, 600), (852, 600), (836, 620)], (214, 84, 96))   # nose
    ring(818, 618, 20, 9, INK, 10, 150)                  # contented smile
    ring(856, 618, 20, 9, INK, 30, 170)
    for wy in (596, 620, 644):                            # whiskers
        capsule(742, wy, 668, wy - 12, 6, WHITE)
        capsule(928, wy, 996, wy - 14, 6, WHITE)
    disc(884, 668, 17, SKY)                               # drool bubble
    disc(878, 662, 6, WHITE)
    # sleep bubbles drifting up from the nose
    for bx, by, br in [(868, 430, 15), (905, 372, 21), (952, 300, 29)]:
        ring(bx, by, br, 7, (190, 228, 240))
        disc(bx - br // 3, by - br // 3, max(4, br // 4), WHITE)


def clock():
    cx, cy, r = 448, 408, 112
    # motion arcs: the bells are ringing themselves apart
    for rr, a0, a1 in [(168, 195, 262), (196, 205, 252), (168, 278, 345),
                       (196, 288, 335)]:
        ring(cx, cy, rr, 13, GOLD, a0, a1)
    # kicking legs, mid-bounce above the belly
    capsule(cx - 52, cy + 96, cx - 108, cy + 168, 34, INK)
    capsule(cx - 52, cy + 96, cx - 108, cy + 168, 22, RED_D)
    ellipse(cx - 122, cy + 178, 34, 17, INK, rot=-24)
    capsule(cx + 56, cy + 94, cx + 44, cy + 182, 34, INK)
    capsule(cx + 56, cy + 94, cx + 44, cy + 182, 22, RED_D)
    ellipse(cx + 40, cy + 196, 34, 17, INK, rot=14)
    # bells, one already flying off its stem
    capsule(cx - 66, cy - 88, cx - 108, cy - 138, 20, INK)
    outlined_ellipse(cx - 128, cy - 150, 52, 36, GOLD, rot=-32)
    capsule(cx + 66, cy - 88, cx + 96, cy - 128, 20, INK)
    outlined_ellipse(cx + 128, cy - 168, 52, 36, GOLD, rot=38)
    capsule(cx + 104, cy - 140, cx + 118, cy - 152, 9, INK)
    disc(cx, cy - r - 12, 17, INK)                        # hammer nub
    capsule(cx, cy - r + 6, cx, cy - r - 12, 12, INK)
    # body
    disc(cx, cy, r + 8, INK)
    disc(cx, cy, r, RED)
    disc(cx, cy, r - 26, FACE)
    for k in (0, 3, 6, 9):                                # four quiet hour dots
        t = math.radians(k * 30)
        disc(cx + (r - 42) * math.sin(t), cy - (r - 42) * math.cos(t), 8, GREY)
    # hands spun to a frantic blur of almost-seven
    capsule(cx, cy, cx - 34, cy + 40, 15, INK)
    capsule(cx, cy, cx + 58, cy - 26, 11, RED_D)
    disc(cx, cy, 13, RED)
    # the face of a clock that has given everything: wide eyes, shouting
    disc(cx - 38, cy - 34, 21, WHITE)
    disc(cx + 34, cy - 38, 21, WHITE)
    disc(cx - 30, cy - 30, 9, INK)                        # pupils locked on the cat
    disc(cx + 42, cy - 34, 9, INK)
    capsule(cx - 60, cy - 66, cx - 22, cy - 54, 11, INK)  # desperate brows
    capsule(cx + 58, cy - 70, cx + 20, cy - 56, 11, INK)
    ellipse(cx + 2, cy + 44, 30, 36, INK)                 # open shout
    ellipse(cx + 2, cy + 58, 19, 17, PINK)
    ellipse(cx - 66, cy + 22, 17, 11, PINK)
    ellipse(cx + 70, cy + 18, 17, 11, PINK)
    # left arm waving a tiny white flag of surrender... no: still fighting,
    # it bangs a spoon against its own bell
    capsule(cx - 104, cy + 18, cx - 172, cy - 52, 30, INK)
    capsule(cx - 104, cy + 18, cx - 172, cy - 52, 19, RED_D)
    capsule(cx - 172, cy - 52, cx - 140, cy - 128, 11, GREY)
    ellipse(cx - 136, cy - 140, 17, 24, GREY, rot=18)
    # right arm: megaphone aimed straight at the flopped ear
    capsule(cx + 104, cy + 26, cx + 168, cy - 6, 30, INK)
    capsule(cx + 104, cy + 26, cx + 168, cy - 6, 19, RED_D)
    poly([(cx + 160, cy - 34), (cx + 262, cy - 78), (cx + 262, cy + 30),
          (cx + 160, cy + 2)], INK)
    poly([(cx + 168, cy - 28), (cx + 252, cy - 66), (cx + 252, cy + 18),
          (cx + 168, cy - 4)], GOLD)
    ellipse(cx + 256, cy - 24, 15, 46, INK)
    ellipse(cx + 256, cy - 24, 9, 36, RED_D)
    # sound waves bouncing off the shut ear
    for rr in (34, 58, 82):
        ring(cx + 286, cy - 24, rr, 12, SKY, -52, 52)
    # sweat flying off with every bounce
    for sx, sy, sr in [(cx - 176, cy - 96, 15), (cx - 150, cy + 66, 12),
                       (cx + 120, cy - 196, 13), (cx - 60, cy - 214, 11)]:
        drop(sx, sy, sr, SKY)


def props():
    # everything else it already tried, abandoned on the rug
    poly([(96, 852), (196, 852), (182, 938), (110, 938)], INK)   # empty bucket
    poly([(106, 860), (186, 860), (174, 928), (118, 928)], GREY)
    ellipse(146, 854, 52, 13, INK)
    ellipse(146, 854, 42, 8, (110, 120, 138))
    drop(222, 916, 12, SKY)
    drop(262, 938, 9, SKY)
    # a feather that tickled nothing
    capsule(300, 940, 392, 886, 8, WHITE)
    ellipse(362, 902, 52, 20, (190, 228, 240), rot=-30)
    ellipse(340, 918, 40, 15, WHITE, rot=-30)


def render():
    background()
    cat()
    props()
    clock()
    # box downsample 2x -> 1024x1024
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) // 4
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) // 4
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) // 4
    raw = b"".join(b"\x00" + bytes(out[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    return png


def main():
    png = render()
    assert len(png) == EXPECTED_BYTES, len(png)
    assert hashlib.sha256(png).hexdigest() == EXPECTED_SHA256
    target = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    with open(target, "wb") as fh:
        fh.write(png)
    print(target, len(png))


if __name__ == "__main__":
    main()
