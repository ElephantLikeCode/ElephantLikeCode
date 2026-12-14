"""Render the pixel elephant's toolkit walk with Python and Pillow 10.1+."""

import argparse
import os
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont

DEFAULT_OUTPUT = Path(__file__).resolve().parent / "build"
W, H, FRAMES, FLOOR = 576, 82, 144, 73
LABELS = ("Python", "TypeScript", "React", "Node.js", "Docker", "SQLite")
CENTERS = range(58, 526, 92)
INK, MINT = "#110f31", "#75ffda"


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


def label_font():
    """Use a local monospace font when possible."""
    choices = ["consolab.ttf"]
    if os.environ.get("WINDIR"):
        choices.append(str(Path(os.environ["WINDIR"]) / "Fonts" / "consolab.ttf"))
    choices.append("DejaVuSansMono-Bold.ttf")
    for name in choices:
        try:
            return ImageFont.truetype(name, 13)
        except OSError:
            continue
    return ImageFont.load_default(size=13)


def scenery():
    """Draw the fixed sky, hills, ground and tool labels once."""
    rng = Random(46)
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = min(1, y / 69) ** 2
        rect(
            d, 0, y, W, 1, (14 + round(t * 85), 17 + round(27 * t), 49 + round(89 * t))
        )
    for i in range(135):
        x, y = rng.randrange(W), rng.randrange(61)
        if any(
            abs(x - a) < 17 and y < 30 or abs(x - a) < 34 and 30 <= y < 46
            for a in CENTERS
        ):
            continue
        d.point((x, y), rng.choice(["#664894", "#5071ab", "#c586bf", "#9384db"]))
    for x in [18, 101, 199, 297, 376, 481, 555]:
        spark(d, x, rng.randrange(6, 30), 1, "#7e6fb1")
    for j, color in enumerate(["#452e7b", "#2f215d", "#1d1b48"]):
        for x in range(W):
            y = round(
                58
                + 5 * j
                + 4 * cos(x / 15 + 2 * j)
                + 2 * sin(x / 7)
                + 2 * sin(x / 37 + j)
            )
            rect(d, x, y, 1, H - y, color)
        for x in range(-5, W, 7):
            y = rng.randint(55, 63) + 4 * j
            if rng.random() < 0.65:
                for k in range(0, 14, 3):
                    r = 1 + k // 4
                    d.polygon(
                        [(x, y + k), (x - r, y + k + 4), (x + r, y + k + 4)], color
                    )
                rect(d, x, y + 6, 1, 10, color)
    for x in range(-2, W, 4):
        y = rng.randrange(67, 74)
        disc(d, x, y, 7, 8, "#18465a")
        rect(d, x, y + 1, 2, 1, "#217482")
        if rng.random() < 0.23:
            rect(d, x + 1, y - 3, 1, 5, "#4a9e91")
            rect(d, x, y - 3, 3, 2, rng.choice(["#ef779e", "#ffe895", "#a48efa"]))
    rect(d, 0, FLOOR, W, H - FLOOR, "#1e1744")
    rect(d, 0, FLOOR, W, 4, "#2b9c8a")
    rect(d, 0, FLOOR, W, 1, "#6cdeb0")
    for x in range(0, W, 3):
        rect(
            d,
            x,
            FLOOR + rng.randrange(1, 4),
            rng.randint(2, 5),
            rng.randint(1, 4),
            "#1d6069",
        )
        rect(d, x, FLOOR + rng.randint(5, 7), 2, 1, "#393066")
        if rng.random() < 0.35:
            rect(d, x, FLOOR, 2, 1, "#c7ef99")
    # Text is rendered at the common baseline for all icons.
    font = label_font()
    for x, label in zip(CENTERS, LABELS):
        d.text((x, 43), label, anchor="ms", font=font, fill=INK)
        d.text((x, 42), label, anchor="ms", font=font, fill="#f6efff")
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
    elif label == "React":
        for a in [0, pi / 3, -pi / 3]:
            pts = []
            for k in range(81):
                u, v = 13 * cos(tau * k / 80), 4.5 * sin(tau * k / 80)
                pts.append(
                    (
                        x + round(u * cos(a) - v * sin(a)),
                        y + round(v * cos(a) + u * sin(a)),
                    )
                )
            d.line(pts, "#65eafa", width=1)
        disc(d, x - 2, y - 2, 5, 5, "#7cf4ff")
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
    else:
        r(-10, -10, 17, 21, "#3866be")
        r(-9, -10, 15, 15, "#67c7f4")
        r(-9, -10, 14, 5, "#a0eaff")
        p(
            [
                (-5, 10),
                (-2, -2),
                (3, -9),
                (8, -12),
                (12, -12),
                (11, -6),
                (7, -2),
                (10, -3),
                (7, 2),
                (2, 4),
                (6, 4),
                (2, 7),
                (-3, 7),
            ],
            "#c8f5ff",
        )
        d.line(
            [(x - 5, y + 11), (x - 3, y + 4), (x + 2, y - 3), (x + 9, y - 10)],
            "#243266",
            width=2,
        )


def elephant(d, x, n):
    # Each pair of legs and the curled trunk follow their own walking cycle.
    k = tau * n / 12
    h = FLOOR - 24 - round(abs(sin(k)))

    def e(u, v, w, z, c):
        disc(d, x + u, h + v, w, z, c)

    def r(u, v, w, z, c):
        rect(d, x + u, h + v, w, z, c)

    lilac, blue, shade = "#b4c6ff", "#918de8", "#6864bc"
    disc(d, x - 16, FLOOR - 1, 32, 4, "#15465b")
    # Tail and feet.
    d.line(
        [(x - 11, h + 13), (x - 17, h + 16), (x - 19, h + 14 + round(sin(k)))], INK, 3
    )
    d.line([(x - 11, h + 13), (x - 17, h + 16), (x - 19, h + 14 + round(sin(k)))], blue)
    for j, (u, phase) in enumerate([(-10, pi), (2, 0), (-12, 0), (1, pi)]):
        px = x + u + round(2 * cos(k + phase))
        z = FLOOR - round(max(0, sin(k + phase)) * 2)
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
    if n % 47 in (15, 16):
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


def render(output_dir):
    """Write the first frame and looping GIF to the selected directory."""
    base = scenery()
    frames = []
    for n in range(FRAMES):
        im = base.copy()
        d = ImageDraw.Draw(im)
        x = (24 + 4 * n) % W
        for label, u in zip(LABELS, CENTERS):
            diff = u - x
            lift = round(max(0, 1 - abs(diff) / 23) * 4)
            symbol(d, label, u, 18 - lift)
            if abs(diff) < 23:
                spark(d, u - 18, 11 - lift, round(lift / 2), "#ffdd9f")
                spark(d, u + 17, 22 - lift, round(lift / 2), MINT)
        # Duplicate the elephant at the seam so it wraps without disappearing.
        for u in (x - W, x, x + W):
            if -23 <= u <= W + 23:
                elephant(d, u, n)
        frames.append(im)
    # Use one palette to prevent shifts in the sky between frames.
    palette = frames[0].quantize(256, dither=0)
    frames = [
        f.quantize(palette=palette, dither=0).resize(
            (2 * W, 2 * H), Image.Resampling.NEAREST
        )
        for f in frames
    ]
    output_dir.mkdir(parents=True, exist_ok=True)
    frames[0].save(output_dir / "tool-walk.png", optimize=True)
    frames[0].save(
        output_dir / "tool-walk.gif",
        save_all=True,
        append_images=frames[1:],
        loop=0,
        duration=70,
        disposal=1,
        optimize=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Where to write the GIF and PNG (default: build next to this script)",
    )
    render(parser.parse_args().output_dir)
