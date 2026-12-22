"""Photometric files: IES LM-63 (.ies) and EULUMDAT (.ldt). Gives the Beam values of
GDTF Table 41: luminous flux, peak intensity, beam angle (50 %) and field angle (10 %)
in the C0-C180 plane, input watts, lamp CCT / CRI when the header has them.
"""
import math
import re


def numbers(text):
    return [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", text)]


def full_angle(angles, intensities, fraction):
    """Full angle where the intensity falls to fraction * peak (linear interpolation),
    symmetric beam assumed when only one half is given."""
    peak = max(intensities)
    level = fraction * peak
    start = intensities.index(peak)
    for i in range(start, len(angles) - 1):
        a, b = intensities[i], intensities[i + 1]
        if a >= level > b:
            edge = angles[i] + (angles[i + 1] - angles[i]) * (a - level) / (a - b)
            return 2 * (edge - angles[start])
    return None


def flux_from_curve(angles_deg, intensities):
    """Rotationally symmetric beam: flux = sum I(theta) 2 pi sin(theta) dtheta."""
    flux = 0.0
    for (a0, i0), (a1, i1) in zip(zip(angles_deg, intensities), zip(angles_deg[1:], intensities[1:])):
        t0, t1 = math.radians(a0), math.radians(a1)
        flux += (i0 * math.sin(t0) + i1 * math.sin(t1)) / 2 * 2 * math.pi * (t1 - t0)
    return flux


def read_ies(text):
    keywords = dict(re.findall(r"^\[(\w+)\]\s*(.*)$", text, re.M))
    body = text[text.index("TILT="):].split("\n", 1)[1]
    values = numbers(body)
    lamps, lumens, multiplier, n_vert, n_horiz = values[0], values[1], values[2], int(values[3]), int(values[4])
    watts = values[12]
    data = values[13:]
    vertical, horizontal = data[:n_vert], data[n_vert:n_vert + n_horiz]
    candela = data[n_vert + n_horiz:n_vert + n_horiz + n_vert * n_horiz]
    first_plane = [c * multiplier for c in candela[:n_vert]]
    return dict(keywords=keywords, lamps=lamps, rated_lumens=None if lumens < 0 else lumens * lamps,
                watts=watts, angles=vertical, planes=horizontal, curve=first_plane)


def read_ldt(text):
    lines = [line.strip() for line in text.splitlines()]
    n_c, n_g = int(float(lines[3])), int(float(lines[5]))
    lamp_sets = int(float(lines[25]))
    row = 26 + 6 * lamp_sets
    lamp_flux = float(lines[26 + 2 * lamp_sets]) if lamp_sets else None
    watts = float(lines[26 + 5 * lamp_sets]) if lamp_sets else None
    row += 10    # direct ratios
    c_angles = [float(x) for x in lines[row:row + n_c]]
    gammas = [float(x) for x in lines[row + n_c:row + n_c + n_g]]
    first = row + n_c + n_g
    curve = [float(x) for x in lines[first:first + n_g]]   # cd/klm, first C plane
    return dict(keywords={"luminaire": lines[8], "lamp": lines[26 + lamp_sets] if lamp_sets else ""},
                rated_lumens=lamp_flux, watts=watts, angles=gammas, planes=c_angles,
                curve=[c * (lamp_flux or 1000) / 1000 for c in curve])


def convert(source, folder, kind):
    text = source.read_text(errors="replace")
    try:
        data = read_ies(text) if kind == "ies" else read_ldt(text)
    except (ValueError, IndexError) as error:
        return dict(facts={}, outputs=[], notes=[f"could not parse the {kind.upper()} file: {error}"])
    curve, angles = data["curve"], data["angles"]
    facts = dict(peak_cd=round(max(curve)), beam_angle=full_angle(angles, curve, 0.5),
                 field_angle=full_angle(angles, curve, 0.1), flux_lm=round(flux_from_curve(angles, curve)),
                 rated_lumens=data["rated_lumens"], watts=data["watts"])
    facts = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in facts.items()}
    lines = [f"{k}: {v}" for k, v in facts.items()] + [f"{k}: {v}" for k, v in data["keywords"].items()]
    (folder / "photometry.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    notes = ["flux integrated over the first C plane (rotational symmetry assumed): "
             "compare with rated_lumens before using it as LuminousFlux"]
    return dict(facts=facts, outputs=["photometry.md"], notes=notes)
