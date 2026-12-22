"""CIE 1931 helpers to turn LED datasheet values into GDTF ColorCIE "x,y,Y" strings.

Approximations (cite them in NOTES.md when used):
- LED spectrum = Gaussian (datasheet peak wavelength and FWHM spectral bandwidth),
- CIE 1931 2deg colour matching functions = Wyman, Sloan & Shirley 2013 multi-lobe fit,
  good for integrating LED spectra; dominant wavelengths use the CIE 1931 locus table
  (data/cie1931_spectral_locus.json), the fit being wrong below ~440 and above ~650 nm,
- Planckian locus = Kim et al. 2002 cubic approximation, CCT = McCamy 1992,
- macro colour = target chromaticity at the maximum output reachable with every emitter
  <= 100 % (small linear program, exact on its vertices).
"""
import json
import math
from itertools import combinations, product
from pathlib import Path

LUMINOUS_EFFICACY_MAX = 683.0  # lm/W at 555 nm (photopic)
D65 = (0.3127, 0.3290)


def _lobe(wl, mu, s1, s2):
    s = s1 if wl < mu else s2
    return math.exp(-0.5 * ((wl - mu) / s) ** 2)


def cmf(wl):
    """CIE 1931 2deg x, y, z bar (Wyman, Sloan & Shirley, JCGT 2013)."""
    x = 1.056 * _lobe(wl, 599.8, 37.9, 31.0) + 0.362 * _lobe(wl, 442.0, 16.0, 26.7) \
        - 0.065 * _lobe(wl, 501.1, 20.4, 26.2)
    y = 0.821 * _lobe(wl, 568.8, 46.9, 40.5) + 0.286 * _lobe(wl, 530.9, 16.3, 31.1)
    z = 1.217 * _lobe(wl, 437.0, 11.8, 36.0) + 0.681 * _lobe(wl, 459.0, 26.0, 13.8)
    return x, y, z


def gaussian_xyz(peak, fwhm):
    """Unnormalised XYZ of a Gaussian spectrum, plus its integral."""
    sigma = fwhm / 2.3548  # FWHM = 2 sqrt(2 ln 2) sigma
    total, xyz = 0.0, [0.0, 0.0, 0.0]
    for wl in range(360, 831):
        power = math.exp(-0.5 * ((wl - peak) / sigma) ** 2)
        total += power
        for k, bar in enumerate(cmf(wl)):
            xyz[k] += power * bar
    return xyz, total


def led_xyz(peak, fwhm, lumens=None, radiant_w=None):
    """Absolute XYZ (Y in lumens) of a coloured LED; radiant_w when the datasheet gives
    watts (royal blue chips usually do) instead of lumens."""
    (x, y, z), total = gaussian_xyz(peak, fwhm)
    if lumens is None:
        lumens = radiant_w * LUMINOUS_EFFICACY_MAX * y / total
    return x / y * lumens, lumens, z / y * lumens


def xy_to_xyz(chromaticity, lumens):
    """White or phosphor LED given by its chromaticity (x, y) and flux."""
    x, y = chromaticity
    return x / y * lumens, lumens, (1 - x - y) / y * lumens


def xy(xyz):
    s = sum(xyz)
    return xyz[0] / s, xyz[1] / s


def mix(names, table):
    return tuple(sum(table[n][k] for n in names) for k in range(3))


def cie(xyz, full_y):
    """ColorCIE string, Y relative to full_y (= 100)."""
    x, y = xy(xyz)
    return f"{x:.4f},{y:.4f},{100 * xyz[1] / full_y:.2f}"


def planck_xy(cct):
    """Kim et al. 2002 approximation of the Planckian locus (1667-25000 K)."""
    t = float(cct)
    if t <= 4000:
        x = -0.2661239e9 / t**3 - 0.2343589e6 / t**2 + 0.8776956e3 / t + 0.179910
    else:
        x = -3.0258469e9 / t**3 + 2.1070379e6 / t**2 + 0.2226347e3 / t + 0.240390
    if t <= 2222:
        y = -1.1063814 * x**3 - 1.34811020 * x**2 + 2.18555832 * x - 0.20219683
    elif t <= 4000:
        y = -0.9549476 * x**3 - 1.37418593 * x**2 + 2.09137015 * x - 0.16748867
    else:
        y = 3.0817580 * x**3 - 5.87338670 * x**2 + 3.75112997 * x - 0.37001483
    return x, y


def mccamy_cct(chromaticity, round_to=100):
    """CCT of a near-white chromaticity (McCamy 1992), rounded."""
    n = (chromaticity[0] - 0.3320) / (0.1858 - chromaticity[1])
    return int(round((449 * n**3 + 3525 * n**2 + 6823.3 * n + 5520.33) / round_to) * round_to)


def _vertex_weights(rows, free, fixed, bounds):
    rhs = [-sum(rows[i][k] * b for i, b in zip(fixed, bounds)) for k in (0, 1)]
    (a, b), (c, d) = (rows[free[0]][0], rows[free[1]][0]), (rows[free[0]][1], rows[free[1]][1])
    det = a * d - b * c
    if abs(det) < 1e-12:
        return None
    w0, w1 = (rhs[0] * d - b * rhs[1]) / det, (a * rhs[1] - rhs[0] * c) / det
    if -1e-9 <= w0 <= 1 + 1e-9 and -1e-9 <= w1 <= 1 + 1e-9:
        return dict(zip(fixed, bounds)) | {free[0]: w0, free[1]: w1}
    return None


def max_luminance_for(target_xy, emitters):
    """Max Y of a mix (each emitter 0..1) whose chromaticity is target_xy.

    Linear program: X - x S = 0, Y - y S = 0 (S = X + Y + Z). An optimum sits on
    a vertex: two free weights solved exactly, the others at 0 or 1.
    """
    tx, ty = target_xy
    rows = [(e[0] - tx * sum(e), e[1] - ty * sum(e)) for e in emitters]
    best = 0.0
    for free in combinations(range(len(emitters)), 2):
        fixed = [i for i in range(len(emitters)) if i not in free]
        for bounds in product((0.0, 1.0), repeat=len(fixed)):
            weights = _vertex_weights(rows, free, fixed, bounds)
            if weights:
                best = max(best, sum(weights[i] * emitters[i][1] for i in weights))
    return best


def spectral_xy(wavelength):
    x, y, z = cmf(wavelength)
    return x / (x + y + z), y / (x + y + z)


def edge_point_at_hue(p1, p2, wavelength, direction=1):
    """Point of segment p1-p2 on the ray from D65 toward (direction -1: away from) the
    spectral colour of the wavelength (2x2 linear system: D65 + s d = p1 + t (p2 - p1)).
    Gives a secondary colour its hue (cyan 490 nm, yellow 578 nm, magenta: -1 x 560 nm)."""
    sx, sy = spectral_xy(wavelength)
    dx, dy = direction * (sx - D65[0]), direction * (sy - D65[1])
    ex, ey = p2[0] - p1[0], p2[1] - p1[1]
    rx, ry = p1[0] - D65[0], p1[1] - D65[1]
    t = (dx * ry - dy * rx) / (ex * dy - ey * dx)  # Cramer, column of t
    return p1[0] + t * ex, p1[1] + t * ey


def _spectral_locus():
    """CIE 1931 2deg spectral locus [(nm, (x, y))], 380-700 nm: the standard table, not the
    Wyman fit above, which folds back below ~440 nm and above ~650 nm."""
    data = json.loads((Path(__file__).parent / "data" / "cie1931_spectral_locus.json").read_text())
    return [(data["start_nm"] + i * data["step_nm"], tuple(p)) for i, p in enumerate(data["xy"])]


def _ray_meets_segment(direction, p1, p2):
    """Fraction t of segment p1-p2 hit by the ray D65 + s * direction (s > 0), else None."""
    (dx, dy), (ex, ey) = direction, (p2[0] - p1[0], p2[1] - p1[1])
    rx, ry = p1[0] - D65[0], p1[1] - D65[1]
    det = ex * dy - ey * dx
    if abs(det) < 1e-12:
        return None
    t, s = (dx * ry - dy * rx) / det, (ex * ry - ey * rx) / det
    return t if 0 <= t <= 1 and s > 0 else None


def dominant_wavelength(chromaticity):
    """Wavelength (nm, 0.1) where the ray from D65 through the point meets the spectral
    locus; None for a purple (the ray meets the line of purples)."""
    direction = (chromaticity[0] - D65[0], chromaticity[1] - D65[1])
    locus = _spectral_locus()
    for (w1, p1), (w2, p2) in zip(locus, locus[1:]):
        t = _ray_meets_segment(direction, p1, p2)
        if t is not None:
            return round(w1 + t * (w2 - w1), 1)
    return None


def _solve3(m, b):
    """Cramer's rule for a 3x3 system m x = b (m as a list of rows); None if singular."""
    def det(a):
        return (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
                + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
    d = det(m)
    if abs(d) < 1e-12:
        return None
    return [det([[b[r] if c == k else m[r][c] for c in range(3)] for r in range(3)]) / d for k in range(3)]


def white_flux_window(rgb, white_xy, targets, step=50):
    """Fluxes of a raw white die for which every measured target colour is reachable with
    0 <= R, G, B <= their full flux. rgb = {name: ((x, y), lumens at full)} (3 dies),
    targets = [((x, y), lumens)], e.g. the measured "full on" and calibrated white.
    Use when the raw white flux is not published: keep the middle of the window."""
    names = list(rgb)
    columns = [xy_to_xyz(rgb[n][0], 1) for n in names]
    m = [[columns[c][r] for c in range(3)] for r in range(3)]
    top = max(lm for _xy, lm in targets)

    def fits(w):
        for xy_t, lm_t in targets:
            rest = [a - b for a, b in zip(xy_to_xyz(xy_t, lm_t), xy_to_xyz(white_xy, w))]
            x = _solve3(m, rest)
            if x is None or any(not 0 <= v <= rgb[n][1] for v, n in zip(x, names)):
                return False
        return True
    return [w for w in range(0, int(top) + 1, step) if fits(w)]


def macro_colour(target, emitters, full_y):
    """'x,y,Y%' of a colour macro: target chromaticity at the max reachable output."""
    x, y = target
    return f"{x:.4f},{y:.4f},{100 * max_luminance_for((x, y), emitters) / full_y:.2f}"
