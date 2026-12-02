"""Common SVG and grayscale PNG output, using only the Python standard library."""

import math
import struct
import zlib
from html import escape

DPI = 300
PT_TO_MM = 25.4 / 72
PPMM = DPI / 25.4


def number(value):
    return f"{value:.5f}".rstrip("0").rstrip(".")


def points_attr(points):
    return " ".join(f"{number(x)},{number(y)}" for x, y in points)


def color(gray):
    return f"#{gray:02x}{gray:02x}{gray:02x}"


def png_chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


class Raster:
    def __init__(self, width, height):
        self.width = round(width * PPMM)
        self.height = round(height * PPMM)
        self.pixels = bytearray(b"\xff") * (self.width * self.height)

    def paint(self, left, top, right, bottom, shade):
        for row in range(max(0, math.floor(top)), min(self.height, math.ceil(bottom))):
            for col in range(max(0, math.floor(left)), min(self.width, math.ceil(right))):
                gray, opacity = shade(col + 0.5, row + 0.5)
                if opacity > 0:
                    index = row * self.width + col
                    self.pixels[index] = round(self.pixels[index] + (gray - self.pixels[index]) * min(opacity, 1))

    def line(self, a, b, width, gray):
        ax, ay = (n * PPMM for n in a)
        bx, by = (n * PPMM for n in b)
        dx, dy = bx - ax, by - ay
        length_sq = dx * dx + dy * dy
        half = width * PPMM / 2 + 0.5

        def shade(x, y):
            t = ((x - ax) * dx + (y - ay) * dy) / length_sq if length_sq else 0
            t = min(1, max(0, t))
            return gray, half - math.hypot(x - ax - t * dx, y - ay - t * dy)

        self.paint(min(ax, bx) - half, min(ay, by) - half,
                   max(ax, bx) + half, max(ay, by) + half, shade)

    def polygon(self, points, gray):
        self.compound_polygon((points,), gray)

    def compound_polygon(self, contours, gray):
        contours = [[(x * PPMM, y * PPMM) for x, y in points] for points in contours]
        pixels = [point for points in contours for point in points]
        xs, ys = zip(*pixels)
        edges = tuple(edge for points in contours for edge in zip(points, points[1:] + points[:1]))

        def shade(x, y):
            count = 0
            for dx, dy in ((-.25, -.25), (-.25, .25), (.25, -.25), (.25, .25)):
                u, v = x + dx, y + dy
                crossings = sum((ay > v) != (by > v) and u < ax + (bx - ax) * (v - ay) / (by - ay)
                                for (ax, ay), (bx, by) in edges)
                count += crossings % 2
            return gray, count / 4

        self.paint(min(xs), min(ys), max(xs), max(ys), shade)

    def circle(self, center, radius, fill, stroke, gradient):
        cx, cy = (n * PPMM for n in center)
        radius *= PPMM
        half_stroke = stroke * PPMM / 2
        outside = radius + half_stroke + .5
        if gradient:
            gx, gy, gr = (n * PPMM for n in gradient[:3])
            stops = gradient[3]

        def shade(x, y):
            d = math.hypot(x - cx, y - cy)
            coverage = outside - d
            if coverage <= 0:
                return 255, 0
            gray = fill
            if gradient:
                t = math.hypot(x - gx, y - gy) / gr
                gray = stops[-1][1]
                for (left, a), (right, b) in zip(stops, stops[1:]):
                    if t <= right:
                        gray = a + (b - a) * max(0, t - left) / (right - left)
                        break
            if half_stroke:
                edge = min(1, max(0, d - radius + half_stroke + .5))
                gray *= 1 - edge
            return gray, coverage

        self.paint(cx - outside, cy - outside, cx + outside, cy + outside, shade)

    def png(self):
        rows = (b"\x00" + self.pixels[start:start + self.width]
                for start in range(0, len(self.pixels), self.width))
        header = struct.pack(">IIBBBBB", self.width, self.height, 8, 0, 0, 0, 0)
        pixels_per_meter = round(DPI / .0254)
        physical = struct.pack(">IIB", pixels_per_meter, pixels_per_meter, 1)
        return (b"\x89PNG\r\n\x1a\n" + png_chunk(b"IHDR", header) + png_chunk(b"pHYs", physical)
                + png_chunk(b"IDAT", zlib.compress(b"".join(rows), 9)) + png_chunk(b"IEND", b""))


class Drawing:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.raster = Raster(width, height)
        self.parts = []

    def polyline(self, points, width, gray=0, dash=None):
        if len(points) < 2:
            return
        style = ""
        if dash:
            style = f' stroke-dasharray="{number(dash[0])} {number(dash[1])}"'
        self.parts.append(f'<polyline points="{points_attr(points)}" fill="none" stroke="{color(gray)}" '
                          f'stroke-width="{number(width)}" stroke-linejoin="round" stroke-linecap="round"{style}/>')
        dash_index, to_boundary = (0, dash[0]) if dash else (0, 0)
        for a, b in zip(points, points[1:]):
            if not dash:
                self.raster.line(a, b, width, gray)
                continue
            length = math.dist(a, b)
            used = 0
            while used < length:
                end = min(length, used + to_boundary)
                if dash_index == 0:
                    interpolate = lambda distance: tuple(u + (v - u) * distance / length for u, v in zip(a, b))
                    self.raster.line(interpolate(used), interpolate(end), width, gray)
                to_boundary -= end - used
                used = end
                if to_boundary < 1e-9:
                    dash_index = 1 - dash_index
                    to_boundary = dash[dash_index]

    def polygon(self, points, gray=0):
        self.parts.append(f'<polygon points="{points_attr(points)}" fill="{color(gray)}"/>')
        self.raster.polygon(points, gray)

    def compound_polygon(self, contours, gray=0):
        path = " ".join(f"M {points_attr(points)} Z" for points in contours)
        self.parts.append(f'<path d="{path}" fill="{color(gray)}" fill-rule="evenodd"/>')
        self.raster.compound_polygon(contours, gray)

    def circle(self, center, radius, fill, stroke, gradient=None):
        paint = color(fill)
        if gradient:
            gx, gy, gr, stops = gradient
            name = f"shade-{len(self.parts)}"
            stops_svg = "".join(f'<stop offset="{number(t)}" stop-color="{color(g)}"/>' for t, g in stops)
            self.parts.append(f'<defs><radialGradient id="{name}" gradientUnits="userSpaceOnUse" '
                              f'cx="{number(gx)}" cy="{number(gy)}" r="{number(gr)}">'
                              f'{stops_svg}</radialGradient></defs>')
            paint = f"url(#{name})"
        outline = f' stroke="#000" stroke-width="{number(stroke)}"' if stroke else ""
        x, y = center
        self.parts.append(f'<circle cx="{number(x)}" cy="{number(y)}" r="{number(radius)}" fill="{paint}"{outline}/>')
        self.raster.circle(center, radius, fill, stroke, gradient)

    def group(self, attrs):
        fields = " ".join(f'{key}="{escape(str(value), quote=True)}"' for key, value in attrs.items())
        self.parts.append(f"<g {fields}>")

    def end_group(self):
        self.parts.append("</g>")

    def svg(self):
        w, h = number(self.width), number(self.height)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" '
                f'viewBox="0 0 {w} {h}" role="img">\n<rect width="{w}" height="{h}" fill="#fff"/>\n'
                + "\n".join(self.parts) + "\n</svg>\n")
