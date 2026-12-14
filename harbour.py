"""
Draw the ElephantLikeCode skyline, one pixel at a time.

Requires Python 3.10+, NumPy and Pillow 10.1+.
Run python harbour.py for a complete loop, or add --still for a quick preview.
The animation is deterministic. Text rendering depends on the fonts available.
"""

from argparse import ArgumentParser
from functools import lru_cache
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor

DEFAULT_OUTPUT = Path(__file__).resolve().parent / "build"
W, H = 512, 182
FRAMES = 112
PROMPTS = ("AI research", "Software engineering", "Cybersecurity")


@lru_cache(maxsize=None)
def terminal_font(size):
    for face in ("consolab.ttf", "DejaVuSansMono-Bold.ttf", "LiberationMono-Bold.ttf"):
        try:
            return ImageFont.truetype(face, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def rgb(c):
    return ImageColor.getrgb("#" + c) if isinstance(c, str) else c


def mix(a, b, t):
    return tuple(round(i + (j - i) * max(0, min(t, 1))) for i, j in zip(rgb(a), rgb(b)))


def use(image):
    """Point the drawing helpers at the current frame."""
    global d, im
    im = image
    d = ImageDraw.Draw(im)


def box(x, y, w, h, c):
    if w > 0 and h > 0:
        d.rectangle((x, y, x + w - 1, y + h - 1), rgb(c))


def line(points, c, k=1):
    d.line(points, fill=rgb(c), width=k)


def poly(points, c):
    d.polygon(points, fill=rgb(c))


def oval(x, y, w, h, c):
    d.ellipse((x, y, x + w - 1, y + h - 1), fill=rgb(c))


def cut(x, y, w, h, r, c):
    for i in range(r):
        box(x + r - i, y + i, w - 2 * (r - i), 1, c)
        box(x + r - i, y + h - 1 - i, w - 2 * (r - i), 1, c)
    box(x, y + r, w, h - 2 * r, c)


def dot(x, y, c):
    d.point((x, y), rgb(c))


def sparkle(x, y, r, c):
    if r:
        box(x - r, y, 2 * r + 1, 1, c)
        box(x, y - r - 1, 1, 2 * r + 3, c)
        if r > 2:
            box(x - 1, y - 1, 3, 3, c)
    dot(x, y, "fffadf")


def sky():
    # Four bands of twilight, with a warm horizon and a pool of moonlight.
    stops = [
        (0, "0d1130"),
        (35, "151746"),
        (78, "322164"),
        (99, "5c318b"),
        (121, "cf538e"),
        (140, "ff986f"),
        (146, "ffc586"),
        (147, "392b66"),
        (163, "1c1d4d"),
        (182, "0b102c"),
    ]
    yy, xx = np.mgrid[:H, :W]
    y = yy + np.where(yy < 140, 6 * np.sin((xx - 210) / 85), 0)
    channels = [np.interp(y, [i for i, c in stops], [rgb(c)[ch] for i, c in stops]) for ch in range(3)]
    a = np.stack(channels, axis=-1)
    dist = (xx - 300) ** 2 + (yy - 48) ** 2
    glow = 0.70 * np.exp(-dist / (28**2)) + 0.48 * np.exp(-dist / (88**2))
    a += glow[:, :, None] * np.array([67, 55, 88])
    a += (np.exp(-((xx - 315) ** 2 / (132**2) + (yy - 118) ** 2 / (40**2))))[:, :, None] * [45, 19, 3]
    a += (np.exp(-((xx - 72) ** 2 / (160**2) + (yy - 68) ** 2 / (54**2))))[:, :, None] * [-13, -6, -14]
    use(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    rng = Random(93)
    for i in range(278):
        x = rng.randrange(W)
        y = rng.randrange(112)
        if 23 < x < 253 and 25 < y < 101 or (x - 300) ** 2 + (y - 48) ** 2 < 530:
            continue
        dot(x, y, rng.choice(["705d9d", "565895", "8774bb", "c391ce", "6983b7", "6c70a0", "b4a9eb"]))
    # A pale harvest moon with clusters of craters.
    for r, tint in [(25, "63549c"), (23, "9276b1"), (21, "e2a3c3"), (20, "fff0cd"), (19, "fffadf")]:
        oval(300 - r, 48 - r, 2 * r + 1, 2 * r + 1, tint)
    for x, y, w, h in [
        (286, 45, 4, 5),
        (288, 49, 6, 5),
        (291, 52, 3, 4),
        (302, 32, 6, 3),
        (307, 34, 4, 4),
        (297, 47, 4, 3),
        (293, 39, 2, 2),
        (297, 59, 6, 3),
        (310, 52, 7, 3),
        (307, 54, 6, 6),
        (304, 58, 4, 2),
    ]:
        oval(x, y, w, h, "ffe7bf")
    # Billowing clouds and streaks at the edges of the sky.
    for x, y, w, h in [
        (-42, 35, 63, 15),
        (233, 77, 60, 8),
        (330, 62, 107, 23),
        (289, 87, 127, 17),
        (413, 76, 123, 38),
        (-22, 105, 76, 7),
        (126, 113, 108, 9),
        (455, 32, 78, 14),
        (250, 99, 62, 4),
    ]:
        shade = im.getpixel((max(x, 0), y))
        for j in range(2):
            col = mix(shade, "ec7dc2", 0.18 if j == 0 else 0.055)
            for i in range(26):
                t = rng.random()
                u = int(t * w)
                v = int(sin(t * pi) * h * rng.uniform(0.25, 1))
                if v > 1:
                    oval(x + u - v, y - v + j * 2, 2 * v, v * 2, col)
                    box(x + u - v, y + j * 2, 2 * v, v, col)
            for i in range(8):
                box(x + rng.randrange(-8, w), y + rng.randrange(3, 7), rng.randrange(6, 20), 1, col)
    for x, y, w, c in [
        (259, 60, 42, "c38ab7"),
        (269, 62, 26, "ebacbe"),
        (279, 63, 29, "f8c2ba"),
        (308, 53, 19, "ffdbbc"),
        (319, 52, 22, "bc82b0"),
        (276, 65, 17, "c58cb3"),
        (243, 61, 12, "a476ac"),
        (217, 88, 25, "925699"),
        (236, 87, 30, "bb619d"),
    ]:
        box(x, y, w, 1, c)
    return im


def city():
    rng = Random(53)
    for hgt, colors in [(22, ["a74d87", "954684", "b95786"]), (17, ["673770", "703775", "763976"])]:
        for i in range(0, W, 5):
            w = rng.randint(2, 12)
            h = int(rng.uniform(0.22, 1) * hgt * (0.8 + 0.3 * cos(i / 16)))
            col = rng.choice(colors)
            box(i, 146 - h, w, h, col)
            if rng.random() < 0.35:
                box(i + 1, 143 - h, w - 2, 4, col)
            if rng.random() < 0.2:
                box(i + 2, 138 - h, 1, 8, col)
            for a in range(1, w - 1, 2):
                for b in range(2, h - 1, 3):
                    if rng.random() < 0.22:
                        box(i + a, 146 - b, 1, 1, "ef8b95")
    # Macau Tower.
    x = 17
    line([(x, 77), (x, 144)], "30235d")
    for i in range(3):
        box(x - 1, 83 + 4 * i, 2, 2, "f792b5")
    for w, y, h, c in [
        (3, 92, 7, "392763"),
        (7, 97, 3, "49326f"),
        (11, 100, 3, "241b4c"),
        (13, 100, 1, "ffae9f"),
        (11, 102, 1, "8dbce1"),
        (7, 103, 2, "231a48"),
        (5, 105, 2, "312359"),
        (3, 107, 37, "271b4c"),
    ]:
        box(x - w // 2, y, w, h, c)
    poly([(x, 113), (x - 4, 144), (x + 4, 144)], "261c4c")
    box(x + 1, 107, 1, 31, "bc518c")
    # Flared, fan-like profile of the Grand Lisboa.
    for j in range(-8, 9):
        x = 89 + j
        y = 116 + round(abs(j) * 0.57)
        line([(x, y), (89 + int(j * 0.45), 136)], "49316f" if j % 2 else "ed839d")
    oval(79, 133, 21, 15, "482964")
    for a in range(82, 97, 3):
        box(a, 136, 1, 4, "ffa983")
    # Marina Bay Sands, the rooftop deck, columns and window lights.
    for x in [222, 242, 262]:
        poly([(x, 113), (x + 10, 113), (x + 12, 143), (x - 3, 143)], "32245e")
        poly([(x + 10, 114), (x + 12, 114), (x + 15, 142), (x + 12, 142)], "a15089")
        for y in range(115, 142, 2):
            box(x, y, 10, 1, "59408b")
            for j in range(0, 10, 2):
                if rng.random() < 0.4:
                    box(x + j, y, 1, 1, rng.choice(["fdb082", "b3bdff", "ff8897"]))
        line([(x - 2, 140), (x + 1, 125), (x + 1, 114)], "ff9a98")
    poly([(214, 108), (232, 110), (270, 109), (281, 106), (277, 111), (273, 113), (221, 113)], "231b50")
    line([(214, 108), (233, 109), (266, 108), (281, 106)], "ffc99a")
    line([(221, 112), (268, 112), (277, 110)], "ff8f8e")
    for i in range(10):
        box(227 + i * 4, 107, 3, 2, "492d68")
    for i in range(2):
        x = 305
        y = 124
        r = 19 - i * 2
        d.ellipse((x - r, y - r, x + r, y + r), outline=rgb(["fd9bb1", "a05f99"][i]))
    for i in range(16):
        a = i * pi / 8
        x = round(305 + 19 * cos(a))
        y = round(124 + 19 * sin(a))
        line([(x, y), (305, 124)], "925486")
        box(x - 1, y, 2, 2, "ffd194")
    line([(297, 146), (305, 124), (313, 146)], "302154", 2)
    # Waterfront buildings and their lights.
    for x in range(-5, W, 6):
        w = rng.randint(4, 13)
        h = rng.randint(4, 12) + int(6 * sin(x / 24))
        if 108 < x < 202:
            h = h // 2
        c = rng.choice(["241948", "342056", "1b1843", "251d52"])
        box(x, 146 - h, w, h, c)
        for u in range(1, w - 1, 3):
            for v in range(2, h - 1, 3):
                if rng.random() < 0.55:
                    box(
                        x + u,
                        146 - v,
                        rng.choice([1, 1, 2]),
                        1,
                        rng.choice(["a77cd3", "51cee7", "fdad93", "ea698f"]),
                    )
    # Cable-stayed bridge across the two waterfronts.
    for x in [125, 172]:
        for j in range(-20, 21, 5):
            line([(x, 124 + abs(j) // 4), (x + j, 142)], "d875a3")
        box(x - 1, 122, 3, 25, "382259")
        box(x + 1, 122, 1, 19, "ffc08f")
        dot(x, 121, "fff4d0")
    box(95, 141, 105, 2, "271d4d")
    for x in range(95, 201, 3):
        box(x, 141, 2, 1, "ffbf83")
    box(0, 146, W, 2, "141733")
    for x in range(0, W, 2):
        if rng.random() < 0.65:
            box(x, 145, 2, 1, rng.choice(["ff9d91", "ffd489", "c681d4", "589add"]))
    for i in range(680):
        x = rng.randrange(330)
        y = rng.randrange(148, H)
        c = rng.choice(["19183e", "382657", "292456", "534084", "201c4d", "363871"])
        box(x, y, rng.randrange(1, 13), 1, c)
    for x in range(0, 325, 5):
        c = rng.choice(["d46796", "694eac", "5e53c3", "6141a4", "b470a8", "7c4a91", "4b4093"])
        for y in range(148, rng.randrange(151, 182)):
            if rng.random() < 0.58:
                box(
                    x + rng.randrange(-3, 4), y, rng.randrange(1, 7), 1, mix(c, "171336", (y - 147) / 38)
                )
    return im


DARK = "0e0d2b"
INK = "17143a"
PLUM = "30235a"
VIOLET = "574e9f"
BLUE = "8381df"
SKIN = "a2acff"
LIT = "8adffc"
MINT = "66ffdf"


def desk():
    # Balcony rail and desk top.
    box(0, 168, W, 3, "0c0d28")
    box(0, 167, W, 1, "644372")
    for x in range(19, W, 44):
        box(x, 169, 4, 15, "0c0d28")
        box(x, 169, 1, 15, "312056")
    poly([(211, 182), (249, 154), (511, 154), (511, 182)], DARK)
    poly([(219, 179), (250, 156), (511, 156), (511, 179)], "342044")
    poly([(224, 177), (251, 157), (511, 157), (511, 176)], "884364")
    line([(217, 178), (511, 178)], "dc6781")
    line([(223, 175), (250, 156), (511, 156)], "ff997f", 2)
    line([(230, 172), (511, 172)], "492448")
    line([(244, 163), (511, 163)], "562b52")
    for x, y, w in [
        (247, 166, 51),
        (234, 174, 90),
        (244, 175, 33),
        (252, 161, 21),
        (283, 169, 60),
        (410, 175, 46),
        (455, 170, 37),
        (379, 175, 27),
        (430, 171, 20),
        (445, 166, 80),
    ]:
        box(x, y, w, 1, "bd5970")
    oval(300, 157, 176, 13, "472345")
    oval(336, 157, 115, 9, "231738")


def elephant(t):
    # Hoodie, hood lining and drawstrings.
    oval(367, 98, 91, 82, DARK)
    oval(369, 100, 86, 77, "672b62")
    oval(369, 104, 82, 66, "bb416c")
    oval(380, 106, 67, 43, "ed646d")
    oval(408, 99, 56, 35, INK)
    oval(409, 101, 52, 30, "ff936b")
    oval(410, 103, 50, 26, "ef5f69")
    oval(413, 104, 45, 21, "ad365f")
    poly([(381, 124), (410, 139), (454, 113), (431, 144), (409, 149)], "922c58")
    line([(388, 124), (410, 137), (454, 115)], "f5816a", 3)
    line([(391, 133), (388, 147)], "602650", 2)
    line([(406, 138), (405, 150)], "602650", 2)
    box(390, 133, 2, 13, "ffdfa1")
    box(406, 138, 2, 12, "ffdda0")
    # Bob by one pixel, keeping the hands in contact with the keys.
    a = round(sin(t * 4 * pi))
    y = a
    oval(325, 62 + y, 44, 48, DARK)
    oval(327, 64 + y, 40, 44, "7379da")
    oval(328, 65 + y, 37, 37, LIT)
    oval(331, 68 + y, 34, 37, "736cba")
    oval(333, 70 + y, 30, 32, "df84b2")
    oval(333, 77 + y, 32, 27, "a45199")
    # Earcup on the far side.
    cut(334, 57 + y, 23, 39, 7, INK)
    cut(336, 60 + y, 17, 32, 6, "454074")
    cut(336, 63 + y, 6, 23, 3, MINT)
    # Head and backlit outline.
    oval(341, 34 + y, 97, 96, DARK)
    oval(343, 36 + y, 93, 92, VIOLET)
    oval(343, 36 + y, 90, 88, BLUE)
    oval(343, 36 + y, 83, 82, SKIN)
    oval(343, 36 + y, 70, 71, LIT)
    oval(345, 39 + y, 77, 75, SKIN)
    oval(345, 41 + y, 67, 68, "b3c4ff")
    oval(350, 75 + y, 73, 46, BLUE)
    oval(343, 72 + y, 72, 43, SKIN)
    oval(343, 74 + y, 65, 36, "b3c4ff")
    oval(349, 85 + y, 38, 28, "bfdeff")
    oval(355, 54 + y, 6, 4, "d2f1ff")
    box(362, 52 + y, 4, 2, "d2f1ff")
    box(359, 59 + y, 2, 2, "d2f1ff")
    # A round near ear with a pink inner fold.
    oval(408, 54 + y, 66, 67, INK)
    oval(409, 56 + y, 63, 63, "635099")
    oval(409, 56 + y, 62, 59, "a196e9")
    oval(419, 56 + y, 51, 52, "f7a6ca")
    oval(412, 58 + y, 57, 55, "9d95e9")
    oval(419, 61 + y, 47, 50, "7564b0")
    oval(420, 64 + y, 45, 47, "ff94b3")
    oval(420, 64 + y, 44, 43, "ca689e")
    oval(420, 65 + y, 41, 34, "ad5594")
    oval(430, 77 + y, 29, 32, "fc8eb1")
    oval(438, 82 + y, 23, 23, "f995b9")
    box(457, 87 + y, 2, 6, "ffb6bc")
    box(454, 94 + y, 2, 3, "ffb6bc")
    # Oversized headphones with a sea-green LED rim.
    for c, x0, y0, x1, y1, w in [
        (DARK, 338, 23, 447, 124, 12),
        ("444274", 340, 25, 445, 122, 8),
        ("6c64a4", 341, 25, 444, 121, 3),
        ("817cc0", 346, 27, 438, 118, 2),
    ]:
        d.arc((x0, y0 + y, x1, y1 + y), 184, 357, fill=rgb(c), width=w)
    d.arc((342, 25 + y, 442, 123 + y), 210, 264, fill=rgb(MINT), width=2)
    d.arc((342, 25 + y, 444, 123 + y), 283, 339, fill=rgb("f5a1bc"), width=2)
    cut(422, 51 + y, 18, 30, 4, DARK)
    cut(424, 53 + y, 14, 27, 3, "45427c")
    box(428, 54 + y, 3, 13, "8275bb")
    box(424, 56 + y, 2, 9, "dcb4eb")
    for x0, y0, w, h, c in [
        (404, 61, 45, 50, DARK),
        (406, 63, 41, 46, "363169"),
        (406, 65, 35, 43, "1a193c"),
        (411, 63, 37, 44, "514886"),
        (414, 64, 34, 41, "7963a5"),
        (415, 66, 33, 39, "29244f"),
        (418, 69, 29, 33, "37718e"),
        (419, 70, 27, 31, MINT),
        (421, 72, 23, 27, "245069"),
        (422, 73, 22, 25, "26224e"),
    ]:
        oval(x0, y0 + y, w, h, c)
    box(415, 76 + y, 1, 19, "9c85c5")
    # An equalizer driven by three different harmonics.
    for i in range(5):
        v = 1 + round((1 + sin(t * 2 * pi * (6 + i) + i)) * (2 - abs(i - 2) * 0.65))
        box(426 + 3 * i, 85 + y - v, 2, v * 2 + 1, MINT)
    # Eyebrows and blinking eyes.
    line([(350, 74 + y), (353, 72 + y), (357, 72 + y)], "5b579e", 2)
    line([(386, 71 + y), (391, 71 + y), (395, 73 + y)], "5b579e", 2)
    shut = min(abs(t - 0.29), abs(t - 0.76), abs(t - 0.813))
    for x in [354, 389]:
        if shut < 0.012:
            line([(x - 4, 86 + y), (x - 2, 87 + y), (x + 2, 87 + y), (x + 4, 85 + y)], INK, 2)
        else:
            o = int(shut < 0.021) * 3
            oval(x - 5, 78 + y + o, 10, 15 - 2 * o, "e3eaff")
            oval(x - 5, 78 + y + o, 9, 14 - 2 * o, DARK)
            if not o:
                box(x - 3, 80 + y, 3, 3, "fcfaff")
                box(x, 87 + y, 2, 2, "847ee0")
                box(x - 2, 89 + y, 2, 1, "76dff9")
    for x in [350, 394]:
        oval(x - 5, 94 + y, 12, 5, "fa92bb")
        for i in range(3):
            line([(x - 2 + 3 * i, 95 + y), (x - 3 + 3 * i, 97 + y)], "de6faa")
    # Little tusk and a curved trunk in front of the keyboard.
    poly([(380, 105 + y), (389, 104 + y), (388, 109 + y), (384, 114 + y), (378, 116 + y)], "504879")
    poly([(380, 105 + y), (387, 105 + y), (385, 110 + y), (379, 114 + y)], "fff4cc")
    tip = round(2 * sin(t * 4 * pi + 0.7))

    def tube(points, r, c):
        line(points, c, 2 * r + 1)
        for px, py in points:
            oval(px - r, py - r, 2 * r + 1, 2 * r + 1, c)

    trunk = [
        (371, 97 + y),
        (371, 111 + y),
        (368, 118 + y),
        (363, 121 + y),
        (356, 121 + y),
        (350, 117 + y + tip),
        (349, 112 + y + tip),
    ]
    tube(trunk, 9, PLUM)
    tube(trunk, 7, VIOLET)
    tube([(x - 1, z - 2) for x, z in trunk], 6, BLUE)
    tube([(x - 1, z - 4) for x, z in trunk], 5, "adccff")
    tube([(x - 3, z - 4) for x, z in trunk[:3]], 2, "c2efff")
    for x, z in [(368, 96), (369, 102), (369, 109)]:
        line([(x - 2, z + y), (x + 2, z + y), (x + 4, z + 1 + y)], "7a90d9")
    oval(340, 103 + y + tip, 16, 10, "595098")
    oval(341, 103 + y + tip, 14, 8, "b4ecff")
    oval(343, 105 + y + tip, 9, 4, "646bb6")
    box(345, 106 + y + tip, 5, 2, "47417f")
    # Sleeves.
    oval(407, 125, 49, 42, DARK)
    oval(409, 127, 45, 38, "ac3461")
    oval(410, 127, 42, 33, "ed5b64")
    oval(410, 127, 39, 24, "ff8668")
    line([(427, 148), (438, 145), (440, 142)], "d7405e", 2)
    line([(432, 153), (445, 149)], "d7405e", 2)
    line([(429, 131), (437, 132), (441, 135)], "ffb175", 2)
    for x, z in [(359, 142), (386, 147)]:
        go = round(1.4 * sin(2 * pi * t * 14 + x))
        cut(x + 13, z - 6 + go, 23, 23, 6, DARK)
        cut(x + 15, z - 4 + go, 19, 19, 5, "8d3056")
        cut(x + 15, z - 4 + go, 18, 15, 4, "ff7765")
        for i in range(3):
            box(x + 22 + 3 * i, z - 2 + go, 1, 11, "c55364")
        cut(x - 3, z - 4 + go, 23, 17, 6, DARK)
        cut(x - 1, z - 2 + go, 19, 13, 4, VIOLET)
        cut(x - 1, z - 2 + go, 18, 10, 4, SKIN)
        box(x + 3, z - 2 + go, 8, 2, LIT)
        for i in range(2):
            box(x + 4 + i * 6, z + 6 + go, 1, 3, "7177c6")


def computer():
    oval(278, 162, 140, 9, "34213d")
    cut(312, 159, 104, 7, 2, DARK)
    box(314, 160, 100, 3, "8da3f3")
    box(328, 163, 85, 2, "473f83")
    box(370, 160, 16, 2, "4e538d")
    box(403, 161, 5, 1, MINT)
    # Hinged screen with a turquoise rim and a </> sticker.
    poly([(271, 110), (275, 106), (334, 106), (339, 109), (353, 160), (351, 165), (286, 165)], DARK)
    poly([(273, 110), (276, 108), (333, 108), (337, 110), (351, 161), (348, 163), (287, 163)], "8371c6")
    poly([(273, 111), (276, 109), (332, 109), (335, 111), (348, 161), (288, 161)], "453c82")
    poly([(274, 111), (276, 109), (332, 109), (332, 111), (289, 150), (284, 150)], "554c95")
    poly([(334, 120), (345, 160), (298, 160)], "39366e")
    line([(277, 108), (334, 108), (336, 110), (349, 157)], "60efd9", 2)
    line([(277, 109), (330, 109)], "d3ffea")
    line([(280, 112), (296, 112)], "9281ca")
    line([(302, 112), (305, 112)], "9281ca")
    for i in range(2):
        c = ["244f72", "8effe1"][i]
        z = 134 - i
        line([(305, z - 4), (300, z), (306, z + 4)], c, 2)
        line([(317, z - 4), (323, z), (318, z + 4)], c, 2)
        line([(313, z - 6), (310, z + 6)], c, 2)
    for x in range(290, 303, 4):
        box(x, 157, 2, 2, "7565a9")
    sparkle(334, 152, 2, "f89db1")
    # Enamel mug.
    oval(237, 162, 36, 6, "422245")
    cut(236, 146, 15, 14, 4, INK)
    cut(238, 148, 12, 10, 3, "ff9c83")
    cut(240, 150, 8, 6, 2, "5e3058")
    cut(244, 143, 24, 22, 3, DARK)
    cut(246, 145, 20, 18, 2, "cc4e72")
    box(248, 146, 14, 16, "ff9176")
    box(248, 146, 2, 14, "ffdb9c")
    box(245, 144, 22, 2, "ffddb1")
    box(247, 144, 18, 1, "6c3946")
    for j, row in enumerate(["11011", "11111", "11111", "01110", "00100"]):
        for k, b in enumerate(row):
            if b == "1":
                box(252 + 2 * k, 150 + 2 * j, 2, 2, "fff1b7")


def plants():
    # A trailing vine in the corner of the window.
    def leaf(x, y, dx, dy, w, p):
        a, b, c = p
        u, v = x + dx, y + dy
        ax, ay = round(x + dx * 0.45), round(y + dy * 0.45)
        side = 1 if dx > 0 else -1
        pts = [(x, y), (ax + side * w, ay - 2), (u, v), (ax - side * w, ay + 2)]
        poly(pts, a)
        poly([(x, y), (ax + side * w, ay - 2), (u, v)], b)
        line([(x, y), (ax + side * w, ay - 2), (u, v)], c)

    pal = ["181934", "304273", "437db2"]
    pal2 = ["151436", "30285a", "624688"]
    pal3 = ["114364", "247f92", "68e5ce"]
    line([(507, 0), (502, 22), (484, 31), (482, 54), (474, 67)], INK, 3)
    line([(511, 0), (487, 6), (464, 8), (442, 3), (419, 11)], "272051", 3)
    line([(508, 1), (499, 18), (504, 36), (501, 67)], INK, 2)
    for i, (x, y, dx, dy, w) in enumerate(
        [
            (433, 6, -21, 8, 5),
            (447, 5, -12, 14, 5),
            (458, 7, -4, 18, 6),
            (470, 7, 9, 14, 6),
            (484, 7, -8, 15, 6),
            (490, 4, 2, 12, 5),
            (502, 15, 8, 14, 6),
            (487, 29, -12, 6, 5),
            (486, 31, 9, 15, 5),
            (483, 38, -11, 10, 4),
            (482, 49, 6, 12, 4),
            (478, 59, -5, 11, 3),
            (502, 32, -6, 16, 5),
            (502, 43, 10, 13, 5),
            (501, 54, -5, 13, 5),
            (501, 63, 1, 15, 4),
        ]
    ):
        leaf(x, y, dx, dy, w, [pal, pal2, pal2][i % 3])
    # A succulent catching light from the monitor.
    oval(453, 160, 59, 9, "342042")
    for i, (x, y, w) in enumerate(
        [
            (463, 118, 7),
            (476, 102, 6),
            (509, 107, 7),
            (498, 113, 9),
            (455, 126, 6),
            (513, 124, 7),
            (472, 119, 7),
            (488, 112, 7),
            (502, 126, 6),
            (479, 125, 6),
        ]
    ):
        leaf(485, 144, x - 485, y - 144, w, [pal, pal, pal3, pal, pal3][i % 5])
    poly([(464, 137), (504, 137), (500, 165), (469, 165)], DARK)
    poly([(467, 140), (502, 140), (498, 163), (471, 163)], "503572")
    poly([(467, 141), (494, 141), (491, 162), (471, 162)], "885289")
    line([(470, 145), (473, 160)], "f29a9a", 2)
    cut(462, 136, 44, 10, 2, DARK)
    box(464, 138, 40, 6, "83558e")
    box(464, 138, 30, 5, "cf7394")
    box(464, 138, 27, 2, "ffc29d")
    box(476, 151, 2, 3, INK)
    box(486, 151, 2, 3, INK)
    box(480, 154, 4, 1, INK)
    # Near side of the balcony.
    for i in range(2):
        rng = Random(334 + i)
        for j in range(24):
            x = rng.randrange(-5, 56)
            h = int((1 - max(x, 0) / 65) * rng.randrange(8, 39))
            leaf(x, 186, rng.randint(-14, 17), -h, 5, [pal, pal2][i])


# Hand-lettered title. Each integer holds one row of six pixels.
FONT = {
    "S": (30, 63, 51, 48, 62, 31, 3, 51, 63, 30),
    "h": (48, 48, 62, 63, 51, 51, 51, 51, 51, 51),
    "e": (0, 0, 30, 63, 51, 63, 48, 48, 63, 30),
    "n": (0, 0, 62, 63, 51, 51, 51, 51, 51, 51),
    "g": (0, 0, 29, 63, 51, 51, 51, 51, 63, 31, 3, 51, 30),
    " ": (),
    "u": (0, 0, 51, 51, 51, 51, 51, 51, 63, 29),
}


def title():
    # Hand-lettered title. A dark extrusion protects contrast over the sunset.
    for off, dy, shade in [(2, 4, "27174d"), (1, 3, "70409a"), (0, 2, "a15bc4"), (0, 0, None)]:
        x = 29 + off
        for ch in "Shenghe Sun":
            for j, row in enumerate(FONT[ch]):
                for i in range(6):
                    if row & (32 >> i):
                        col = shade or mix("fffef4", "e4cdff", (j - 4) / 8)
                        box(x + 3 * i, 42 + 3 * j + dy, 3, 3, col)
            x += 13 if ch == " " else 23
    # Small terminal prompt.
    cut(29, 21, 18, 13, 2, "64fbe1")
    line([(33, 24), (36, 27), (33, 30)], "132040", 2)
    box(38, 30, 5, 1, "132040")
    font = terminal_font(15)
    d.text((52, 22), "ElephantLikeCode", font=font, anchor="lt", fill=rgb("86ffe9"))


def prompt(t):
    k = (t * len(PROMPTS) + 0.40) % len(PROMPTS)
    s = PROMPTS[int(k)]
    factor = max(0, min(1, min((k % 1) / 0.28, (1 - k % 1) / 0.16)))
    txt = s[: round(len(s) * factor)]
    font = terminal_font(16)
    for dy, c in [(1, "281642"), (0, "ffcca7")]:
        line([(30, 88 + dy), (35, 92 + dy), (30, 96 + dy)], c, 2)
        d.text((44, 86 + dy), txt, font=font, anchor="lt", fill=rgb(c))
    if factor < 1 or t * 10 % 1 < 0.57:
        box(46 + round(font.getlength(txt)), 85, 7, 14, "72ffe5")


def life(t):
    for i, (x, y) in enumerate(
        [
            (15, 22),
            (202, 28),
            (256, 19),
            (279, 84),
            (239, 33),
            (330, 17),
            (364, 12),
            (90, 12),
            (237, 93),
            (318, 78),
        ]
    ):
        r = round(1.2 + 1.1 * sin(t * tau * (2 + i % 3) + i * 3))
        sparkle(x, y, r, ["9eefff", "ffb68c", "fed0ea"][i % 3])
    for offset, x, y, v in [(0.05, 295, 1, 75), (0.56, 196, 0, 52)]:
        q = (t - offset) % 1
        if q < 0.19:
            q = q / 0.19
            for i in range(34, 0, -1):
                u = round(x - v * q + i)
                z = round(y + q * 32 - i * 0.42)
                if z <= 0:
                    continue
                dot(u, z, mix(im.getpixel((u, z)), "e6ddff", sin(q * pi) * (1 - i / 34) ** 2))
            if 0.12 < q < 0.81:
                sparkle(round(x - v * q), round(y + q * 32), 1, "ffd8ee")
    # Pin lights on the tower, traffic on the bridge, reflections.
    box(16, 76, 2, 2, "ff8386" if (t * 4) % 1 < 0.34 else "993568")
    for i in range(4):
        x = 99 + int((97 * t + 24 * i) % 97)
        box(x, 140, 3, 1, "fff0bc")
    rng = Random(50)
    for i in range(85):
        x = rng.randrange(5, 240)
        y = rng.randrange(148, 178)
        a = sin(t * tau * (1 + i % 3) + i)
        if a > -0.3:
            u = x + round(a * 2)
            box(
                u,
                y,
                round(1 + (1 + a) * 2),
                1,
                mix(im.getpixel((u, y)), WATER_COLORS[i % 4], (0.42 + a * 0.44) * (1 - (y - 148) / 35)),
            )
    # Wisps from the cup.
    for k in range(2):
        for i in range(18):
            h = (i + t * 36) % 18
            x = 252 + 7 * k + round(sin(h * 0.39 + t * tau + k) * 2)
            y = 141 - int(h)
            box(
                x, y, 2, 1, mix(im.getpixel((x, y)), "ffe7d6", (0.65 - h * 0.035) * (0.8 + 0.2 * cos(i)))
            )
    for j in range(2):
        phase = (t * 2 + j * 0.51) % 1
        x = 474 + int(phase * 9) + j * 9
        y = 95 - int(phase * 29) - j * 5
        color = mix(im.getpixel((x, y)), "aaffee", min(1, sin(phase * pi) * 1.6))
        oval(x, y, 4, 3, color)
        box(x + 3, y - 6, 1, 8, color)
        box(x + 3, y - 6, 4, 2, color)


WATER_COLORS = ["ff968f", "68ecfe", "ffc08c", "9c83ee"]


def prepare():
    """Paint the fixed skyline once, then reuse it across frames."""
    sky()
    city()
    title()
    return im.copy()


def frame(base, t):
    """Compose the animated layers for a phase t in [0, 1)."""
    use(base.copy())
    life(t)
    prompt(t)
    desk()
    elephant(t)
    computer()
    plants()
    return im


def render(output_dir, still=False):
    output_dir.mkdir(exist_ok=True, parents=True)
    base = prepare()
    size = (W * 2, H * 2)
    if still:
        frame(base, 0).resize(size, Image.Resampling.NEAREST).save(output_dir / "harbour.png")
        return
    # Use one palette for the entire loop to avoid flicker in the night sky.
    samples = Image.new("RGB", (W, H * 8))
    for i in range(8):
        samples.paste(frame(base, i / 8), (0, i * H))
    palette = samples.quantize(256, method=Image.Quantize.MEDIANCUT, dither=0)
    frames = []
    for i in range(FRAMES):
        img = frame(base, i / FRAMES).quantize(palette=palette, dither=0)
        frames.append(img.resize(size, Image.Resampling.NEAREST))
    frames[0].save(
        output_dir / "night-shift.gif",
        save_all=True,
        append_images=frames[1:],
        duration=80,
        loop=0,
        optimize=True,
        disposal=1,
    )
    frames[0].save(output_dir / "harbour.png")


if __name__ == "__main__":
    parser = ArgumentParser(description="Render a pixel elephant coding by the harbour.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Where to save the images (default: build/ next to this file)",
    )
    parser.add_argument("--still", action="store_true", help="Render a preview PNG only")
    options = parser.parse_args()
    render(options.output_dir, options.still)
