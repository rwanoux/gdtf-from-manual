"""Parts shared by the fixed fixtures (PAR, profile, PC / Fresnel, blinder, strobe):
the stirrup (hanging bracket with tilt lock knobs) and the thumbnail pose.

Layout names: STIRRUP (u_bracket spec: outer_x, arm, half_y, top, pivot_z, below,
corner) and KNOB (radius, length). The stirrup is the root geometry: origin = top of the
crossbar, where the clamp bolts; the body hangs from the pivot, beam toward -Z.
"""
from families import details, shapes

STIRRUP_MATERIALS = ("body", "metal", "rubber")
BOLT_HOLE = 0.0065   # half size of the clamp bolt hole (M12 / 13 mm)


def stirrup_builder(L):
    s, knob = L.STIRRUP, L.KNOB

    def build(bm, lod):
        shapes.u_bracket(bm, s, lod, 0)
        if lod == "high":   # clamp bolt hole, before the knobs touch the bracket
            details.face_slots(bm, 2, 1, 0.0, (-BOLT_HOLE, -BOLT_HOLE, 0), (BOLT_HOLE, BOLT_HOLE, 0), 1, 0, 1,
                               depth=0.8 * s["top"], fill=1.0)
        details.pivot_discs(bm, s["outer_x"] - 0.001, s["outer_x"] + knob["length"], s["pivot_z"],
                            knob["radius"], lod, 2, grip=True)
    return build


def thumbnail(L, tilt=-60.0, pose="stirrup", direction=(0.45, -1.0, 0.35)):
    """pose "stirrup": standing on its stirrup, the body tilted toward the camera (PAR, small
    PC). pose "feet": resting on feet under the body (control box, base), stirrup up, beam
    level, like most PC / Fresnel product photos; the feet are on the body's +Y side.
    direction: the camera; flip the sign of x to show the other side, as the photo does."""
    if pose == "feet":
        return dict(axes={"Body": ("X", -90.0)}, standing=False, leg_height=0.0, direction=direction)
    return dict(axes={"Body": ("X", tilt)}, standing=True, leg_height=0.0, direction=direction)
