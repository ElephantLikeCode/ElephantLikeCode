"""Draw a waterfront walk through ten tools. Requires Python 3.10+ and Pillow 10.1+."""

import argparse
from functools import lru_cache
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont

DEFAULT_OUTPUT = Path(__file__).resolve().parent / "build"
INK, MINT = "#100e2e", "#72ffe2"
# Section, accent, tools and their centres in the wide and stacked layouts.
GROUPS = (
    ("AI & DATA", MINT, ("Python", "PyTorch", "NumPy", "scikit-learn"),
     (34, 97, 159, 234), (36, 103, 174, 254)),
    ("WEB DEV", "#aebaff", ("TypeScript", "React", "Node.js"),
     (333, 404, 463), (61, 156, 249)),
    ("SYSTEMS & TOOLS", "#ffc181", ("Java", "Docker", "Git"),
     (523, 583, 640), (61, 156, 249)),
)
# Width, height, horizontal pixels per frame. Each lap ends on a full stride.
WIDE = (672, 138, 3)
STACKED = (304, 294, 2)


def rect(d, x, y, w, h, c):
    d.rectangle((x, y, x + w - 1, y + h - 1), c)


def disc(d, x, y, w, h, c):
    d.ellipse((x, y, x + w - 1, y + h - 1), c)


def spark(d, x, y, r, c):
    if r < 0:
        return
    rect(d, x - r, y, 2 * r + 1, 1, c)
    rect(d, x, y - r, 1, 2 * r + 1, c)
    if r > 0:
        d.point((x, y), "#fff5d5")


def blend(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def sections(size):
    if size == STACKED:
        for i, (title, color, labels, _, centres) in enumerate(GROUPS):
            yield 12, size[0] - 13, i * 78, title, color, tuple(zip(labels, centres))
    else:
        edges = ((12, 275), (294, 481), (500, 659))
        for (left, right), (title, color, labels, centres, _) in zip(edges, GROUPS):
            yield left, right, 0, title, color, tuple(zip(labels, centres))


@lru_cache
def lettering(size):
    for filename in ("consolab.ttf", "DejaVuSansMono-Bold.ttf", "Menlo.ttc"):
        try:
            return ImageFont.truetype(filename, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def skyline(d, w, sea, rng):
    """Layer distant windows and a few landmarks between the sky and the pier."""
    for height, sides, glow in (
        (17, ("#9d558e", "#ac5b8a", "#894888"), "#ffab96"),
        (14, ("#513675", "#583978", "#593078"), "#eb89be"),
        (10, ("#292150", "#312356", "#251e4b"), "#80cade"),
    ):
        x = -1
        while x < w:
            b = rng.randint(3, 10)
            h = rng.randint(3, height)
            col = rng.choice(sides)
            rect(d, x, sea - h, b, h, col)
            if rng.random() < 0.42:
                rect(d, x + 1, sea - h - 2, b - 2, 3, col)
            for y in range(sea - h + 2, sea - 1, 3):
                for u in range(x + 1, x + b - 1, 2):
                    if rng.random() < 0.29:
                        d.point((u, y), glow)
            x += b + rng.randrange(3)

    # Macau Tower, the bridge, and the three towers of Marina Bay Sands.
    x = round(w * (0.113 if w > 400 else 0.224))
    rect(d, x, sea - 32, 1, 32, "#32215b")
    rect(d, x, sea - 32, 1, 2, "#ffd8af")
    for off, half, h, c in (
        (26, 1, 5, "#3a235c"), (23, 3, 4, "#372258"),
        (22, 5, 2, "#ffc493"), (21, 5, 1, "#39265f"),
        (20, 4, 1, "#8ccae3"), (19, 2, 3, "#28234e"),
        (17, 1, 17, "#20194d"),
    ):
        rect(d, x - half, sea - off, 2 * half + 1, h, c)
    rect(d, x + 1, sea - 16, 1, 13, "#ec8eaa")
    x = w // 2
    for a in (x - 23, x + 23):
        for u in (-17, -12, -7, 7, 12, 17):
            d.line((a, sea - 21, a + u, sea - 6), "#ed94b2")
        rect(d, a - 1, sea - 23, 3, 23, "#31215a")
        rect(d, a - 1, sea - 23, 1, 18, "#88c6ed")
        rect(d, a, sea - 24, 1, 2, "#ffd794")
    rect(d, x - 53, sea - 7, 106, 4, "#241c48")
    rect(d, x - 51, sea - 7, 102, 1, "#84a4e2")
    for j in range(-48, 50, 6):
        d.point((x + j, sea - 8), "#fff0bf")
    x = round(w * 0.868)
    for j in (-13, 0, 13):
        a = x + j
        d.polygon([(a - 4, sea - 18), (a + 3, sea - 18),
                   (a + 5, sea), (a - 6, sea)], "#281e52")
        for off in range(3, 18, 3):
            rect(d, a - 3, sea - off, 6, 1, "#72518c")
            rect(d, a - 3, sea - off, 2, 1, "#ffba90")
        rect(d, a + 3, sea - 17, 1, 15, "#70a4d7")
    d.polygon([(x - 24, sea - 22), (x + 24, sea - 22),
               (x + 20, sea - 18), (x - 20, sea - 18)], "#36255f")
    rect(d, x - 23, sea - 22, 47, 1, "#ffd0a3")
    rect(d, x - 19, sea - 20, 38, 1, "#83d5e6")
    rect(d, x + 15, sea - 24, 5, 2, "#523374")
    rect(d, 0, sea - 2, w, 2, "#17183f")


def scenery(size):
    w, h, _ = size
    floor, sea = h - 10, h - 25
    rng = Random(46)
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    stops = (
        (0, (10, 13, 38)), (sea - 56, (24, 22, 60)), (sea - 40, (43, 31, 82)),
        (sea - 25, (99, 52, 125)), (sea - 12, (227, 102, 155)),
        (sea, (251, 171, 120)), (sea + 1, (80, 55, 126)), (floor, (26, 29, 68)),
    )
    for (lo, a), (hi, b) in zip(stops, stops[1:]):
        for y in range(lo, hi):
            rect(d, 0, y, w, 1, blend(a, b, (y - lo) / (hi - lo)))

    for _ in range(w * sea // 300):
        x, y = rng.randrange(w), rng.randrange(sea - 20)
        if any(7 < y - top < 19 or 59 <= y - top < 77 or
               (21 <= y - top < 59 and any(abs(x - u) < 20 for _, u in tools))
               for _, _, top, _, _, tools in sections(size)):
            continue
        d.point((x, y), rng.choice(("#413e83", "#53639e", "#806ab4", "#644787")))
    for i in range(w // 15):
        x, y = rng.randrange(w), rng.randrange(sea - 27, sea - 10)
        c = blend(im.getpixel((x, y)), (253, 154, 186), 0.23)
        rect(d, x, y, rng.randint(5, 33), 1, c)
        rect(d, x + 5, y - 1, rng.randint(4, 11), 1, c)

    skyline(d, w, sea, rng)
    # Reflections, then a raised timber boardwalk with strips of light.
    for i in range(w // 3):
        x = rng.randrange(w)
        tint = rng.choice(("#e987ad", "#a783d4", "#78d7ee", "#ffb488"))
        for j in range(4):
            y = sea + rng.randrange(1, 15)
            col = blend(im.getpixel((x, y)), tuple(bytes.fromhex(tint[1:])), rng.uniform(0.12, 0.7))
            rect(d, x + rng.randrange(-2, 3), y, rng.randint(1, 6), 1, col)
    rect(d, 0, floor, w, 10, "#14132f")
    rect(d, 0, floor, w, 1, "#8ae4d2")
    rect(d, 0, floor + 1, w, 3, "#406886")
    rect(d, 0, floor + 4, w, 1, "#223058")
    for x in range(0, w, 16):
        d.line((x, floor + 1, x - 3, floor + 3), "#283560")
        rect(d, x + 2, floor + 6, 13, 1, "#35305f")
        rect(d, x + 1, floor + 8, 2, 2, "#292452")
        if x % 64 == 0:
            rect(d, x + 3, floor + 6, 7, 2, "#705172")
            rect(d, x + 4, floor + 6, 5, 1, "#ffbf91")
    return im


def symbol(d, label, x, y):
    """Draw a tool around a movable centre point."""

    def r(u, v, w, h, c):
        rect(d, x + u, y + v, w, h, c)

    def p(points, c):
        d.polygon([(x + a, y + b) for a, b in points], c)

    if label == "Python":
        for s, c, z in [(1, "#55b3f8", "#a5e5ff"), (-1, "#ffd25c", "#fff1a4")]:

            def stroke(u, v, w, h, c):
                r(u if s == 1 else -u - w, v if s == 1 else -v - h, w, h, c)

            for u, v, w, h in [
                (-5, -12, 10, 1),
                (-6, -11, 12, 4),
                (-6, -8, 12, 1),
                (0, -7, 6, 3),
                (-10, -6, 16, 4),
                (-11, -5, 15, 4),
                (-12, -3, 5, 7),
                (-11, 4, 4, 2),
            ]:
                stroke(u, v, w, h, c)
            stroke(-4, -12, 8, 1, z)
            stroke(-4, -10, 2, 2, INK)
    elif label == "PyTorch":
        flame = "#ff6038"
        d.arc((x - 11, y - 9, x + 11, y + 13), -36, 224, flame, 4)
        p([(-8, -6), (0, -14), (0, -8), (-6, -2)], flame)
        disc(d, x + 2, y - 10, 5, 5, "#ff7950")
        r(-7, 8, 3, 1, "#ff8b56")
        r(-4, 10, 7, 1, "#ff8b56")
    elif label == "NumPy":
        # Three-dimensional grid of tiles on the top and left, N on the right.
        for i in range(2):
            for j in range(2):
                a, b = (i - j) * 6, -13 + (i + j) * 3
                p([(a, b), (a + 4, b + 2), (a, b + 4), (a - 4, b + 2)], "#76d6f2")
                a, b = -12 + i * 6, -5 + i * 3 + j * 7
                p([(a, b), (a + 4, b + 2), (a + 4, b + 7), (a, b + 5)], "#519bde")
        p([(1, 1), (4, -1), (9, 5), (9, -4), (12, -6), (12, 7),
           (9, 9), (4, 3), (4, 12), (1, 14)], "#84b5ff")
    elif label == "scikit-learn":
        # Two intersecting lobes of the blue and orange mark.
        disc(d, x - 15, y - 4, 16, 15, "#55bada")
        p([(-13, -2), (-6, -8), (3, -7), (8, 0), (0, 6), (-7, 9)], "#55bada")
        disc(d, x - 3, y - 11, 18, 18, "#ff9f36")
        p([(-6, -5), (0, -9), (8, -3), (6, 7), (-2, 10), (-8, 7), (-8, 0)], "#ff9f36")
    elif label == "TypeScript":
        r(-11, -11, 22, 22, "#387ae1")
        r(-10, -11, 20, 1, "#75c3ff")
        r(-11, -10, 1, 20, "#75c3ff")
        r(-8, -2, 8, 2, "#ffffff")
        r(-5, -1, 2, 10, "#ffffff")
        for j, row in enumerate([30, 63, 51, 48, 60, 30, 7, 3, 51, 63, 30]):
            for k in range(6):
                if row & (32 >> k):
                    r(2 + k, j - 2, 1, 1, "#ffffff")
    elif label == "Node.js":
        p([(0, -13), (11, -7), (11, 6), (0, 12), (-11, 6), (-11, -7)], "#96e56a")
        p([(0, -10), (9, -5), (9, 5), (0, 10), (-9, 5), (-9, -5)], "#193541")
        r(-5, -5, 2, 10, "#b7ff8a")
        r(4, -5, 2, 10, "#b7ff8a")
        d.line((x - 4, y - 5, x + 4, y + 4), "#b7ff8a", width=2)
    elif label == "Docker":
        blue = "#4bb8ff"
        for u, h in enumerate([1, 2, 2, 3, 1]):
            for v in range(h):
                r(-12 + u * 4, -3 - v * 4, 3, 3, blue)
        p(
            [
                (-14, 1),
                (8, 1),
                (10, 0),
                (10, -5),
                (12, -4),
                (13, -2),
                (16, -2),
                (15, 0),
                (12, 1),
                (10, 2),
                (8, 5),
                (4, 8),
                (0, 9),
                (-8, 9),
                (-11, 7),
                (-13, 5),
            ],
            blue,
        )
        r(-13, 1, 21, 1, "#9be4ff")
        r(-10, 4, 2, 2, INK)
        r(-8, 8, 9, 1, "#2983e5")
    elif label == "Java":
        for pts, tint in (
            ([(1, -14), (1, -12), (-4, -8), (-4, -6), (-1, -3)], "#ff7643"),
            ([(6, -10), (2, -7), (1, -5), (2, -3), (1, -1)], "#ff9356"),
        ):
            d.line([(x + a, y + b) for a, b in pts], tint, 2)
        blue = "#63c7ff"
        d.arc((x - 9, y - 1, x + 7, y + 3), -16, 263, blue, 2)
        d.arc((x + 3, y, x + 11, y + 6), -93, 95, blue, 2)
        for dy, half in ((3, 6), (6, 5), (9, 12), (11, 9)):
            d.arc((x - half - 1, y + dy - 2, x + half - 1, y + dy + 2),
                  2, 178, "#8cdbff" if dy < 8 else blue, 2)
    elif label == "Git":
        p([(-13, -1), (-1, -13), (1, -13), (13, -1), (13, 1),
           (1, 13), (-1, 13), (-13, 1)], "#ff664e")
        d.line((x - 7, y - 8, x + 4, y + 3), INK, 2)
        r(-3, -4, 2, 11, INK)
        for u, v in [(-2, -4), (4, 2), (-2, 6)]:
            disc(d, x + u - 2, y + v - 2, 5, 5, INK)


@lru_cache
def badge(label):
    """Cache each sprite. Render thin orbits and tiny lettering at display scale."""
    tile = Image.new("RGBA", (36, 36))
    if label != "React":
        symbol(ImageDraw.Draw(tile), label, 18, 18)
    tile = tile.resize((72, 72), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(tile)
    if label == "React":
        for a in (0, pi / 3, -pi / 3):
            points = []
            for k in range(91):
                u, v = 27 * cos(tau * k / 90), 10 * sin(tau * k / 90)
                points.append((36 + round(u * cos(a) - v * sin(a)),
                               36 + round(v * cos(a) + u * sin(a))))
            d.line(points, "#66e5fb", width=3)
        disc(d, 32, 32, 9, 9, "#83f3ff")
    elif label == "scikit-learn":
        d.text((38, 36), "learn", fill="#ffffff", font=lettering(14), anchor="mm")
    return tile


def elephant(d, x, n, floor):
    # Opposite pairs of legs alternate as the backpack bobs and the trunk curls.
    k = tau * n / 8
    h = floor - 24 - round(abs(sin(k)))

    def e(u, v, w, z, c):
        disc(d, x + u, h + v, w, z, c)

    def r(u, v, w, z, c):
        rect(d, x + u, h + v, w, z, c)

    lilac, blue, shade = "#b4c6ff", "#918de8", "#6864bc"
    disc(d, x - 16, floor - 1, 32, 4, "#15465b")
    # Tail and feet.
    d.line(
        [(x - 11, h + 13), (x - 17, h + 16), (x - 19, h + 14 + round(sin(k)))], INK, 3
    )
    d.line([(x - 11, h + 13), (x - 17, h + 16), (x - 19, h + 14 + round(sin(k)))], blue)
    for j, (u, phase) in enumerate([(-10, pi), (2, 0), (-12, 0), (1, pi)]):
        px = x + u + round(4 * cos(k + phase))
        z = floor - round(max(0, -sin(k + phase)) * 3)
        rect(d, px, z - 8, 7, 8, INK)
        rect(d, px + 1, z - 7, 5, 6, blue if j >= 2 else "#574d9c")
        if j >= 2:
            rect(d, px + 3, z - 3, 3, 2, lilac)
    e(-15, 8, 25, 14, INK)
    e(-14, 9, 23, 12, shade)
    e(-13, 9, 22, 10, blue)
    # Coral hiking pack with gold clasp.
    r(-15, 6, 13, 10, INK)
    r(-14, 5, 11, 12, INK)
    r(-13, 6, 9, 10, "#ce4864")
    r(-14, 7, 10, 7, "#ff873f")
    r(-13, 6, 8, 2, "#ffc364")
    r(-14, 10, 10, 1, "#be3f59")
    r(-10, 9, 3, 3, "#ffe992")
    # Face, cheek, tusk.
    e(-5, 0, 20, 20, INK)
    e(-4, 1, 18, 18, blue)
    e(-3, 1, 17, 15, lilac)
    r(2, 1, 7, 1, "#8aeaff")
    r(9, 3, 2, 1, "#e2efff")
    r(6, 12, 4, 2, "#fb86b6")
    if n % 59 in (22, 23):
        r(8, 10, 4, 1, INK)
    else:
        r(8, 6, 4, 6, INK)
        r(9, 7, 2, 2, "#ffffff")
        r(10, 10, 1, 1, "#8b97da")
    r(9, 15, 3, 2, "#fff6c4")
    r(11, 16, 2, 2, "#fff6c4")
    # Ear.
    e(-8, 3, 14, 15, INK)
    e(-7, 4, 12, 13, blue)
    e(-6, 5, 10, 10, lilac)
    e(-5, 6, 8, 9, "#e47caa")
    e(-4, 7, 7, 7, "#ffacb9")
    r(-4, 5, 4, 1, "#e4f1ff")
    tip = round(sin(k) * 1.4)
    points = [
        (x + 13, h + 12),
        (x + 14, h + 16),
        (x + 17, h + 17),
        (x + 19, h + 16),
        (x + 19, h + 13 + tip),
    ]
    for radius, col in [(3, INK), (2, blue), (1, lilac)]:
        d.line(points, col, 2 * radius + 1)
        for a, b in points:
            disc(d, a - radius, b - radius, 2 * radius + 1, 2 * radius + 1, col)
    r(18, 11 + tip, 3, 1, "#54509a")
    r(12, 13, 3, 1, shade)
    r(13, 15, 2, 1, shade)


def signboard(size):
    """Set the text once at output resolution so longer names stay readable."""
    sky = scenery(size)
    d = ImageDraw.Draw(sky)
    for left, right, top, title, color, tools in sections(size):
        middle, y = (left + right) // 2, top + 13
        space = round(lettering(26).getlength(title) / 4) + 11
        for start, end in [(left, middle - space), (middle + space, right)]:
            rect(d, start, y, end - start, 1, "#3b3a68")
        for x in (middle - space, middle + space):
            spark(d, x, y, 2, color)
        for x in (left, right):
            rect(d, x - 1, y - 1, 3, 3, "#6e689f")
    board = sky.resize((size[0] * 2, size[1] * 2), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(board)
    for left, right, top, title, color, tools in sections(size):
        d.text((left + right, top * 2 + 26), title, anchor="mm", font=lettering(26), fill=color)
        for label, x in tools:
            for y, c in [(67, INK), (66, "#fffbff")]:
                d.text((x * 2, (top + y) * 2), label, anchor="mm", font=lettering(28 if size == STACKED else 29), fill=c)
    return board


def frame(board, size, n):
    w, h, speed = size
    n %= w // speed
    x = (36 + speed * n) % w
    layer = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(layer)
    out = board.copy()
    for _, _, top, _, color, tools in sections(size):
        for label, u in tools:
            distance = abs(u - x)
            t = max(0, 1 - distance / 25)
            lift = round(4 * sin(pi * t / 2) ** 2)
            y = top + 41 - lift
            tile = badge(label)
            out.paste(tile, (2 * u - 36, 2 * y - 36), tile)
            if lift:
                spark(d, u - 19, y - 8, lift // 2, "#ffdd9f")
                spark(d, u + 18, y + 6, lift // 2, color)
    for u in (x - w, x, x + w):
        if -28 <= u <= w + 28:
            elephant(d, u, n, h - 10)
            for j in (0, 1, 2):
                offset = (n + 5 * j) % 8
                if offset < 6:
                    d.point((u - 17 - 2 * offset, h - 12 - j - offset // 2),
                            ("#fff3a1", "#ff9c78", "#adbcfe")[offset // 2])
    layer = layer.resize(board.size, Image.Resampling.NEAREST)
    out.paste(layer, mask=layer)
    return out


def render(output_dir, size, still=False):
    """Write a reduced-motion still and a looping walk with identical lettering."""
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = "tool-walk-mobile" if size == STACKED else "tool-walk"
    board = signboard(size)
    first = frame(board, size, 0)
    palette = first.quantize(256, dither=0)
    first.save(output_dir / (stem + ".png"), optimize=True)
    if still:
        return
    frames = (frame(board, size, n).quantize(palette=palette, dither=0)
              for n in range(1, size[0] // size[2]))
    first.quantize(palette=palette, dither=0).save(
        output_dir / (stem + ".gif"), save_all=True, append_images=frames,
        loop=0, duration=50 if size == WIDE else 70, disposal=1, optimize=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--still", action="store_true", help="Preview both layouts as PNGs only")
    args = parser.parse_args()
    for layout in (WIDE, STACKED):
        render(args.output_dir, layout, args.still)
