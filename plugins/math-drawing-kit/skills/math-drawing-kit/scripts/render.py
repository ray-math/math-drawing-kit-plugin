"""Render bounded polynomial graphs and probability balls to PNG and editable SVG."""

import argparse
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

from drawing import Drawing, PT_TO_MM

ASSETS = Path(__file__).resolve().parents[1] / "assets"
AXIS = 0.65 * PT_TO_MM
CURVE = 1.15 * PT_TO_MM
GLYPHS = {
    "1": ("317", "678"), "2": ("31245678",), "4": ("5345", "258"),
    "5": ("21034587", "76"), "6": ("213678543",), "7": ("0127",),
    "8": ("1302543678541",), "9": ("5430125876",),
}
GRID = ((0, 0), (.5, 0), (1, 0), (0, .5), (.5, .5), (1, .5), (0, 1), (.5, 1), (1, 1))
OVAL = tuple((.5 + .5 * math.cos(i * math.tau / 32), .5 + .5 * math.sin(i * math.tau / 32))
             for i in range(33))
CURVED_GLYPHS = {
    "0": (OVAL,),
    "O": (OVAL,),
    "3": (((.12, .15), (.35, .02), (.69, .02), (.89, .14), (.9, .27), (.76, .41), (.47, .48),
           (.77, .53), (.94, .68), (.93, .83), (.77, .95), (.43, .99), (.15, .91), (.04, .82)),),
    "x": (((.1, .12), (.95, .91)), ((.95, .08), (.02, .94))),
    "y": (((.05, .07), (.46, .58)), ((.94, .07), (.49, .63), (.22, .94), (.03, 1.02))),
}


def label(drawing, text, center, height, gray=0):
    glyph_width = height * .53
    advance = glyph_width + height * .23
    left = center[0] - ((len(text) - 1) * advance + glyph_width) / 2
    top = center[1] - height / 2
    drawing.group({"aria-label": text})
    for index, char in enumerate(text):
        strokes = CURVED_GLYPHS.get(char)
        if strokes is None:
            strokes = [tuple(GRID[int(p)] for p in stroke) for stroke in GLYPHS[char]]
        for stroke in strokes:
            points = [(left + index * advance + x * glyph_width, top + y * height)
                      for x, y in stroke]
            drawing.polyline(points, .18, gray)
    drawing.end_group()


@lru_cache(maxsize=1)
def ball_font():
    try:
        from matplotlib import get_data_path
        from matplotlib.font_manager import FontProperties
        from matplotlib.textpath import TextPath

        font_file = Path(get_data_path()) / "fonts" / "ttf" / "cmr10.ttf"
        properties = FontProperties(fname=str(font_file))
        # Flatten curves at a larger size than the final figure to retain detail.
        reference = TextPath((0, 0), "0123456789", size=100, prop=properties)
        return TextPath, properties, float(reference.get_extents().height)
    except (ImportError, OSError, RuntimeError):
        print("Warning: Computer Modern Roman is unavailable. Ball numbers use built-in strokes.", file=sys.stderr)
        return None


def ball_number(drawing, text, center, height, gray):
    font = ball_font()
    if font is None:
        label(drawing, text, center, height, gray)
        return

    text_path, properties, reference_height = font
    outline = text_path((0, 0), text, size=100, prop=properties)
    ink = outline.get_extents()
    ink_x = float((ink.x0 + ink.x1) / 2)
    ink_y = float((ink.y0 + ink.y1) / 2)
    scale = height / reference_height
    cx, cy = center
    contours = [[(cx + (float(x) - ink_x) * scale, cy - (float(y) - ink_y) * scale)
                 for x, y in contour[:-1]] for contour in outline.to_polygons()]
    drawing.group({"aria-label": text, "data-font": "Computer Modern Roman"})
    drawing.compound_polygon(contours, gray)
    drawing.end_group()


def scalar(value, lo, hi):
    if type(value) not in (int, float) or not lo <= value <= hi:
        raise ValueError(f"Expected a number between {lo} and {hi}.")
    return float(value)


def interval(value):
    a, b = value
    a, b = scalar(a, -100, 100), scalar(b, -100, 100)
    if b - a < .05:
        raise ValueError("Each interval must increase and span at least 0.05.")
    return a, b


def arrow(drawing, start, tip):
    drawing.polyline((start, tip), AXIS)
    dx, dy = tip[0] - start[0], tip[1] - start[1]
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    drawing.polygon((tip, (tip[0] - 1.8 * ux - .48 * uy, tip[1] - 1.8 * uy + .48 * ux),
                          (tip[0] - 1.8 * ux + .48 * uy, tip[1] - 1.8 * uy - .48 * ux)))


def polynomial(drawing, coefficients, domain, x_range, y_range):
    if not isinstance(coefficients, list) or not 1 <= len(coefficients) <= 5:
        raise ValueError("Provide one to five polynomial coefficients in descending degree.")
    coefficients = [scalar(c, -1000, 1000) for c in coefficients]
    lo, hi = interval(domain)
    xmin, xmax = interval(x_range)
    ymin, ymax = interval(y_range)
    if lo < xmin or hi > xmax:
        raise ValueError("The domain must fit inside x_range.")
    pad = 5
    span_x, span_y = drawing.width - 2 * pad, drawing.height - 2 * pad

    def point(x, y):
        return (pad + span_x * (x - xmin) / (xmax - xmin),
                pad + span_y * (ymax - y) / (ymax - ymin))

    if ymin <= 0 <= ymax:
        start, end = point(xmin, 0), point(xmax, 0)
        arrow(drawing, start, end)
        label(drawing, "x", (end[0] - 1, end[1] + 2.2), 2)
    if xmin <= 0 <= xmax:
        start, end = point(0, ymin), point(0, ymax)
        arrow(drawing, start, end)
        label(drawing, "y", (end[0] - 2.1, end[1] + .7), 2)
    if xmin <= 0 <= xmax and ymin <= 0 <= ymax:
        x, y = point(0, 0)
        label(drawing, "O", (x - 1.7, y + 1.8), 2.1)

    # Clip each sampled line to the vertical drawing interval.
    previous = None
    visible = []
    for i in range(801):
        x = lo + (hi - lo) * i / 800
        y = 0
        for coefficient in coefficients:
            y = y * x + coefficient
        if previous is not None:
            px, py = previous
            if min(y, py) <= ymax and max(y, py) >= ymin:
                a, b = max(ymin, min(ymax, py)), max(ymin, min(ymax, y))
                t1 = (a - py) / (y - py) if y != py else 0
                t2 = (b - py) / (y - py) if y != py else 1
                first = point(px + (x - px) * t1, a)
                last = point(px + (x - px) * t2, b)
                if visible and math.dist(visible[-1], first) > 1e-8:
                    drawing.polyline(visible, CURVE)
                    visible = []
                if not visible:
                    visible.append(first)
                visible.append(last)
            elif visible:
                drawing.polyline(visible, CURVE)
                visible = []
        previous = (x, y)
    if visible:
        drawing.polyline(visible, CURVE)


def probability_balls(drawing, balls):
    if not isinstance(balls, list) or not 1 <= len(balls) <= 6:
        raise ValueError("Provide one to six balls.")
    variants = json.loads((ASSETS / "ball.json").read_text(encoding="utf-8"))["variants"]
    columns = min(len(balls), 3)
    spacing = drawing.width / (columns + .5)
    for index, entry in enumerate(balls):
        tone = entry["tone"]
        if tone not in variants:
            raise ValueError("Unknown ball tone.")
        number = entry.get("number")
        if number is not None and (type(number) is not int or not 0 <= number <= 99):
            raise ValueError("Ball numbers must be integers from 0 to 99.")
        row, col = divmod(index, columns)
        n_in_row = min(columns, len(balls) - row * columns)
        x = drawing.width / 2 + (col - (n_in_row - 1) / 2) * spacing
        y = (row + .5) * spacing
        part = variants[tone]["parts"][0]
        shade = part["shade"]
        scale = spacing * .91
        cx, cy = shade["center"]
        gradient = (x + cx * scale, y - cy * scale, shade["radius"] * scale,
                    [(position, round(level * 255)) for position, level in shade["stops"]])
        drawing.circle((x, y), part["radius"] * scale, 255, CURVE * part["width_scale"], gradient)
        if number is not None:
            ball_number(drawing, str(number), (x, y), min(4, spacing * .25),
                        255 if tone in ("dark", "dark_gray") else 0)


def render(spec, output):
    parameters = dict(spec)
    figure = parameters.pop("type")
    width = scalar(parameters.pop("width_mm", 80), 30, 120)
    if figure == "polynomial":
        drawing = Drawing(width, .78 * width)
        polynomial(drawing, **parameters)
    elif figure == "balls":
        balls = parameters["balls"]
        if set(parameters) != {"balls"} or not isinstance(balls, list) or not 1 <= len(balls) <= 6:
            raise ValueError("Provide one to six balls.")
        columns = min(len(balls), 3)
        drawing = Drawing(width, math.ceil(len(balls) / columns) * width / (columns + .5))
        probability_balls(drawing, balls)
    else:
        raise ValueError("Supported types are polynomial and balls.")

    output.mkdir()
    (output / "figure.svg").write_text(drawing.svg(), encoding="utf-8", newline="\n")
    (output / "figure.png").write_bytes(drawing.raster.png())
    (output / "input.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        render(json.loads(args.input.read_text(encoding="utf-8")), args.output)
    except (OSError, KeyError, ValueError, TypeError) as exc:
        parser.error(str(exc))
