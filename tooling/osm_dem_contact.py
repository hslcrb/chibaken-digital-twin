"""Exact contact sampling for Chiba's regular triangle-split GSI DEM."""

from math import ceil, floor


def triangle_height(rows, half, step, x, y):
    """Evaluate the same SW→NE diagonal and two planes as the Blender mesh."""
    u, v = (x + half) / step, (y + half) / step
    last = len(rows) - 1
    if not (-1e-8 <= u <= last + 1e-8 and -1e-8 <= v <= last + 1e-8):
        raise ValueError(f"DEM sample outside grid at ({x}, {y})")
    u, v = min(max(u, 0), last), min(max(v, 0), last)
    i, j = min(last-1, floor(u)), min(last-1, floor(v))
    a, b = u-i, v-j
    s, t, p, q = rows[j][i], rows[j][i+1], rows[j+1][i], rows[j+1][i+1]
    return s+(t-s)*a+(q-t)*b if a >= b else s+(q-p)*a+(p-s)*b


def triangle_edge_cuts(a, b, half, step):
    """Sorted t values strictly within an edge crossing a DEM triangle boundary."""
    ax, ay = a
    bx, by = b
    hits = []
    # The SW→NE diagonals lie on x−y = k*step. Each diagonal line only
    # overlaps SW→NE segments between its lattice vertices, so x/y and
    # x−y intersections together are sufficient; no resampling by distance.
    for start, end in ((ax+half, bx+half), (ay+half, by+half), (ax-ay, bx-by)):
        d = end-start
        if abs(d) <= 1e-12:
            continue
        lo, hi = sorted((start, end))
        for k in range(floor(lo/step)+1, ceil(hi/step)):
            t = (k*step-start)/d
            if 1e-9 < t < 1-1e-9:
                hits.append(t)
    result = []
    for t in sorted(hits):
        # A DEM vertex is shared by up to three line families.
        if not result or t-result[-1] > 1e-9:
            result.append(t)
    return result


def ground_contact_edge(a, b, height, half, step, tolerance=.03):
    """Terrain breakpoints needed to limit the original wall error to tolerance."""
    ax, ay = a
    dx, dy = b[0]-ax, b[1]-ay
    za, zb = height(*a), height(*b)
    points = []
    bent = False
    for t in triangle_edge_cuts(a, b, half, step):
        x, y = ax+t*dx, ay+t*dy
        z = height(x, y)
        points.append((x, y, z))
        bent |= abs(z-(za+t*(zb-za))) > tolerance
    # A coplanar edge needs no new vertices. Otherwise keep each true
    # breakpoint to avoid interpolation overshoot in shallow subsegments.
    return points if bent else []


def ground_contact_ring(ring, height, half, step, tolerance=.03):
    """Densify only height bends that exceed tolerance, preserving 2D footprint."""
    result = []
    for i, a in enumerate(ring):
        b = ring[(i+1) % len(ring)]
        result.append((*a, height(*a)))
        result.extend(ground_contact_edge(a, b, height, half, step, tolerance))
    return result
