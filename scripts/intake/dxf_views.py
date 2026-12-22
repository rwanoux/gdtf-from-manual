"""Split a drawing into its views (front, side, top, iso...) and give each one's size:
the overall dimensions a GDTF Model needs, even when the drawing has no DIMENSION.

Coarse occupancy grid over the drawing, cells touched by geometry, dilated by a gap,
then connected components: each component = one view (or the title block / border).
"""
GRID = 300            # cells along the longest side
GAP_CELLS = 2         # geometry closer than this joins the same view


def _cells(lines, x0, y0, cell):
    occupied = set()
    for _closed, pts in lines:
        for (ax, ay), (bx, by) in zip(pts, pts[1:] or pts):
            steps = max(1, int(max(abs(bx - ax), abs(by - ay)) / cell))
            for i in range(steps + 1):
                x, y = ax + (bx - ax) * i / steps, ay + (by - ay) * i / steps
                occupied.add((int((x - x0) / cell), int((y - y0) / cell)))
    return occupied


def _components(occupied):
    seen, groups = set(), []
    for start in occupied:
        if start in seen:
            continue
        stack, group = [start], []
        seen.add(start)
        while stack:
            cx, cy = stack.pop()
            group.append((cx, cy))
            for dx in range(-GAP_CELLS, GAP_CELLS + 1):
                for dy in range(-GAP_CELLS, GAP_CELLS + 1):
                    near = (cx + dx, cy + dy)
                    if near in occupied and near not in seen:
                        seen.add(near)
                        stack.append(near)
        groups.append(group)
    return groups


def views(lines, extents):
    """[(width, height, (x0, y0, x1, y1))] of each view, largest first (drawing units)."""
    (x0, y0), (x1, y1) = extents
    cell = max(x1 - x0, y1 - y0) / GRID or 1.0
    found = []
    for group in _components(_cells(lines, x0, y0, cell)):
        gx = [c[0] for c in group]
        gy = [c[1] for c in group]
        box = (x0 + min(gx) * cell, y0 + min(gy) * cell, x0 + (max(gx) + 1) * cell, y0 + (max(gy) + 1) * cell)
        found.append((round(box[2] - box[0], 1), round(box[3] - box[1], 1), tuple(round(v, 1) for v in box)))
    found.sort(key=lambda v: -v[0] * v[1])
    return [v for v in found if v[0] * v[1] > 0.002 * (x1 - x0) * (y1 - y0)]
