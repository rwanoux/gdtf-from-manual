"""Draw the parsed DXF (dxf.structure) as an SVG, 1 drawing unit = 1 SVG unit, Y up
flipped to SVG's Y down, black hairlines: a readable preview of a dimension drawing.

Entities: LINE, LWPOLYLINE / POLYLINE, CIRCLE, ARC, ELLIPSE, SPLINE (through its
control or fit points), SOLID, INSERT (blocks with position, scale, rotation; nested).
Texts are drawn as SVG text at their insertion point (heights kept).
"""
import math

ARC_STEP_DEG = 6
MAX_BLOCK_DEPTH = 6


def f(codes, code, index=0, default=0.0):
    values = codes.get(code, [])
    return float(values[index]) if len(values) > index else default


def points(codes, cx=10, cy=20):
    return [(float(x), float(y)) for x, y in zip(codes.get(cx, []), codes.get(cy, []))]


def arc_points(cx, cy, radius, start, end):
    end = end + 360 if end <= start else end
    steps = max(2, int((end - start) / ARC_STEP_DEG))
    return [(cx + radius * math.cos(math.radians(start + (end - start) * i / steps)),
             cy + radius * math.sin(math.radians(start + (end - start) * i / steps))) for i in range(steps + 1)]


def ellipse_points(codes):
    cx, cy, mx, my, ratio = f(codes, 10), f(codes, 20), f(codes, 11), f(codes, 21), f(codes, 40, default=1)
    t0, t1 = f(codes, 41), f(codes, 42, default=math.tau)
    t1 = t1 + math.tau if t1 <= t0 else t1
    steps = max(8, int((t1 - t0) / math.radians(ARC_STEP_DEG)))
    ts = [t0 + (t1 - t0) * i / steps for i in range(steps + 1)]
    return [(cx + mx * math.cos(t) - my * ratio * math.sin(t), cy + my * math.cos(t) + mx * ratio * math.sin(t)) for t in ts]


def shapes(kind, codes):
    """Polylines [(closed, [(x, y)])] of one entity, in its own coordinates."""
    if kind == "LINE":
        return [(False, [(f(codes, 10), f(codes, 20)), (f(codes, 11), f(codes, 21))])]
    if kind == "LWPOLYLINE":
        return [(int(f(codes, 70)) & 1 == 1, points(codes))]
    if kind == "CIRCLE":
        return [(True, arc_points(f(codes, 10), f(codes, 20), f(codes, 40), 0, 360))]
    if kind == "ARC":
        return [(False, arc_points(f(codes, 10), f(codes, 20), f(codes, 40), f(codes, 50), f(codes, 51)))]
    if kind == "ELLIPSE":
        return [(False, ellipse_points(codes))]
    if kind == "SPLINE":
        return [(False, points(codes, 11, 21) or points(codes))]
    if kind == "SOLID":
        return [(True, points(codes, 10, 20) + points(codes, 11, 21) + points(codes, 13, 23) + points(codes, 12, 22))]
    return []


def transform(matrix, point):
    a, b, c, d, e, g = matrix
    return a * point[0] + b * point[1] + c, d * point[0] + e * point[1] + g


def insert_matrix(parent, codes, base):
    """parent o (insert point + rotation . scale . (p - block base point))."""
    sx, sy, angle = f(codes, 41, default=1), f(codes, 42, default=1), math.radians(f(codes, 50))
    cos, sin, (bx, by) = math.cos(angle), math.sin(angle), base
    ix, iy = f(codes, 10), f(codes, 20)
    la, lb, ld, le = sx * cos, -sy * sin, sx * sin, sy * cos
    lc, lg = ix - la * bx - lb * by, iy - ld * bx - le * by
    a, b, c, d, e, g = parent
    return (a * la + b * ld, a * lb + b * le, a * lc + b * lg + c, d * la + e * ld, d * lb + e * le, d * lc + e * lg + g)


def collect(items, blocks, bases, matrix=(1, 0, 0, 0, 1, 0), depth=0):
    """World polylines and texts of a record list, INSERTs expanded."""
    lines, texts = [], []
    for kind, codes in items:
        if kind == "INSERT" and depth < MAX_BLOCK_DEPTH:
            name = codes.get(2, [""])[0]
            inner = insert_matrix(matrix, codes, bases.get(name, (0.0, 0.0)))
            inner_lines, inner_texts = collect(blocks.get(name, []), blocks, bases, inner, depth + 1)
            lines += inner_lines
            texts += inner_texts
        elif kind in ("TEXT", "MTEXT") and codes.get(1):
            x, y = transform(matrix, (f(codes, 10), f(codes, 20)))
            texts.append((x, y, f(codes, 40, default=2.5), "".join(codes.get(3, [])) + codes[1][0]))
        else:
            lines += [(closed, [transform(matrix, p) for p in pts]) for closed, pts in shapes(kind, codes) if pts]
    return lines, texts


def world(structure):
    return collect(structure["entities"], structure["blocks"], structure["block_bases"])


def svg(structure, margin=5.0):
    lines, texts = world(structure)
    xs = [x for _c, pts in lines for x, _y in pts] or [0, 1]
    ys = [y for _c, pts in lines for _x, y in pts] or [0, 1]
    x0, y0, x1, y1 = min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin
    width, height = x1 - x0, y1 - y0
    stroke = max(width, height) / 1500
    body = []
    for closed, pts in lines:
        d = "M" + " L".join(f"{x - x0:.3f},{y1 - y:.3f}" for x, y in pts) + (" Z" if closed else "")
        body.append(f'<path d="{d}"/>')
    for x, y, h, content in texts:
        safe = content.replace("&", "&amp;").replace("<", "&lt;")
        body.append(f'<text x="{x - x0:.2f}" y="{y1 - y:.2f}" font-size="{h:.2f}" fill="#c00000" stroke="none">{safe}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.3f} {height:.3f}" '
            f'width="{width:.1f}" height="{height:.1f}"><rect width="100%" height="100%" fill="white"/>'
            f'<g fill="none" stroke="black" stroke-width="{stroke:.4f}">' + "\n".join(body) + "</g></svg>\n",
            ((min(xs), min(ys)), (max(xs), max(ys))))
