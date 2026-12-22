"""Panel connectors and small panel parts, reusable for any fixture (metres).

Canonical orientation (WiringObject model): origin = centre of the part on the panel
surface, its face toward -Y, protrusion from y = 0 to y < 0, X = width, Z = height
(top of the connector toward +Z). The fixture places it with the WiringObject matrix.
Dimensions approximate the Neutrik D-size, powerCON, IEC 60320 catalogue sizes.
Only the "high" level is detailed: lower levels are the bounding box (same extents).
CONNECTORS keys = gdtf_kit.library.LIBRARY_MODELS (build_models.py checks it).
"""
import math

from mesh_kit import box, circle_points, cylinder, extrude_xz, lathe, loft, placed, rounded_rect_points

HOUSING, INSERT, CONTACT = 0, 1, 2  # material slots
NEUTRAL = ("connector housing", "connector insert", "contact")
D_FLANGE = (0.013, 0.0155)          # D-size half width (X), half height (Z)
TRUE1_FLANGE = (0.0155, 0.018)
FLANGE_T = 0.002


def _flange(bm, half, screws=True, mat=HOUSING):
    hx, hz = half
    pts = rounded_rect_points(hx, hz, 0.002, 3)
    loft(bm, [(0.0, pts), (-FLANGE_T, pts)], mat, transform=placed(rot_x=-90))
    if screws:  # two M3 heads on a diagonal, as on D-size flanges
        for sx, sz in ((-hx + 0.0035, hz - 0.0035), (hx - 0.0035, -hz + 0.0035)):
            cylinder(bm, 0.0026, FLANGE_T, FLANGE_T + 0.0008, 10, HOUSING,
                     transform=placed(sx, 0, sz, rot_x=90), caps=(False, True))


def _face_disc(bm, radius, depth, mat, segments=24):
    """Round body from the flange face (y = -FLANGE_T) to y = -depth."""
    cylinder(bm, radius, FLANGE_T, depth, segments, mat, transform=placed(rot_x=90), caps=(False, True))


def _pins(bm, count, radius, length, female):
    angles = {3: (210, 330, 90), 4: (225, 315, 45, 135), 5: (198, 270, 342, 54, 126)}[count]
    for a in angles:
        x, z = radius * math.cos(math.radians(a)), radius * math.sin(math.radians(a))
        if female:  # socket holes: dark rings just proud of the insert
            cylinder(bm, 0.0011, length, length + 0.0003, 8, CONTACT,
                     transform=placed(x, 0, z, rot_x=90), caps=(False, True))
        else:
            cylinder(bm, 0.0008, FLANGE_T + 0.001, length, 8, CONTACT,
                     transform=placed(x, 0, z, rot_x=90), caps=(False, True))


def _latch(bm, z):
    box(bm, (-0.002, -0.0045, z - 0.0035), (0.002, -FLANGE_T, z + 0.0035), INSERT, skip=("+y",))


def xlr(bm, pins, male):
    _flange(bm, D_FLANGE)
    if male:  # metal shell (outer wall, front rim, inner wall) around the recessed insert
        profile = [(0.00975, FLANGE_T), (0.00975, 0.008), (0.0085, 0.008), (0.0085, 0.003), (0, 0.003)]
        lathe(bm, profile, 24, [HOUSING, HOUSING, HOUSING, INSERT], transform=placed(rot_x=90))
        _pins(bm, pins, 0.0044 if pins == 3 else 0.0048, 0.007, female=False)
    else:  # flat insert with sockets and the push latch above
        _face_disc(bm, 0.0095, 0.003, INSERT)
        _pins(bm, pins, 0.0044 if pins == 3 else 0.0048, 0.003, female=True)
        _latch(bm, 0.0118)


def ethercon(bm):
    _flange(bm, D_FLANGE)
    _face_disc(bm, 0.0095, 0.003, HOUSING)
    box(bm, (-0.006, -0.0032, -0.005), (0.006, -0.003, 0.005), INSERT, skip=("+y",))
    _latch(bm, -0.0118)


def rj45_socket(bm):
    """Bare RJ45 jack behind a panel cut-out (no D flange)."""
    box(bm, (-0.008, -0.0015, -0.007), (0.008, 0.0, 0.007), HOUSING, skip=("+y",))
    box(bm, (-0.006, -0.0017, -0.0045), (0.006, -0.0015, 0.0045), INSERT, skip=("+y",))


def powercon_true1(bm, inlet):
    _flange(bm, TRUE1_FLANGE)
    if inlet:  # protruding collar with a key and the centre contact
        profile = [(0.0122, FLANGE_T), (0.0122, 0.012), (0.0105, 0.012), (0.0105, 0.004), (0, 0.004)]
        lathe(bm, profile, 32, [HOUSING, HOUSING, HOUSING, INSERT], transform=placed(rot_x=90))
        box(bm, (-0.0015, -0.012, 0.0105), (0.0015, -0.004, 0.0122), HOUSING)
        cylinder(bm, 0.003, 0.004, 0.009, 12, CONTACT, transform=placed(rot_x=90), caps=(False, True))
    else:  # recessed socket with a centre post
        _face_disc(bm, 0.0122, 0.004, HOUSING, 32)
        cylinder(bm, 0.0085, 0.004, 0.0043, 32, INSERT, transform=placed(rot_x=90), caps=(False, True))
        cylinder(bm, 0.0035, 0.0043, 0.006, 16, CONTACT, transform=placed(rot_x=90), caps=(False, True))


def powercon(bm, inlet):
    """powerCON NAC3MPA (blue, power in) / NAC3MPB (grey, power out): square flange, round
    socket with a key notch; housing material = the colour slot."""
    _flange(bm, (0.0155, 0.0155))
    _face_disc(bm, 0.0118, 0.005, HOUSING, 32)
    cylinder(bm, 0.0090, 0.005, 0.0053, 32, INSERT, transform=placed(rot_x=90), caps=(False, True))
    key_z = 0.0095 if inlet else -0.0095
    box(bm, (-0.0016, -0.0058, key_z - 0.0012), (0.0016, -0.005, key_z + 0.0012), CONTACT, skip=("+y",))


def _iec_outline(hx, hz, chamfer):
    """C14 / C13 keyed shape: rectangle with the two top corners chamfered."""
    return [(-hx, -hz), (hx, -hz), (hx, hz - chamfer), (hx - chamfer, hz), (-hx + chamfer, hz), (-hx, hz - chamfer)]


def iec_c14_inlet(bm):
    """IEC 60320 C14 appliance inlet (snap-in): bezel, recessed keyed cavity, 3 blades."""
    extrude_xz(bm, rounded_rect_points(0.0155, 0.0115, 0.0015, 2), 0.0, -0.003, HOUSING)
    extrude_xz(bm, _iec_outline(0.0120, 0.0078, 0.0040), -0.003, -0.0032, INSERT)
    for x, z in ((-0.007, -0.002), (0.007, -0.002), (0.0, 0.004)):
        box(bm, (x - 0.0010, -0.0045, z - 0.0020), (x + 0.0010, -0.0032, z + 0.0020), CONTACT, skip=("+y",))


def iec_c13_outlet(bm):
    """IEC 60320 C13 panel socket (link out): bezel and a raised keyed body with 3 holes."""
    extrude_xz(bm, rounded_rect_points(0.0155, 0.0115, 0.0015, 2), 0.0, -0.002, HOUSING)
    extrude_xz(bm, _iec_outline(0.0120, 0.0078, 0.0040), -0.002, -0.009, INSERT)
    for x, z in ((-0.007, -0.002), (0.007, -0.002), (0.0, 0.004)):
        box(bm, (x - 0.0011, -0.0092, z - 0.0021), (x + 0.0011, -0.009, z + 0.0021), CONTACT, skip=("+y",))


def cable_gland(bm):
    """PG / M20 cable gland with its cord stub (hard-wired fixtures, IP rated)."""
    hexagon = circle_points(0.0125, 6, math.radians(30))
    loft(bm, [(0.0, hexagon), (-0.006, hexagon)], HOUSING, transform=placed(rot_x=-90))
    lathe(bm, [(0.0110, 0.006), (0.0100, 0.014), (0.0060, 0.020), (0.0045, 0.022)], 16,
          [HOUSING, HOUSING, HOUSING], transform=placed(rot_x=90))
    cylinder(bm, 0.0045, 0.022, 0.050, 12, INSERT, transform=placed(rot_x=90), caps=(False, True))


def usb_a_socket(bm):
    box(bm, (-0.0075, -0.0015, -0.0045), (0.0075, 0.0, 0.0045), HOUSING, skip=("+y",))
    box(bm, (-0.0060, -0.0017, -0.0028), (0.0060, -0.0015, 0.0028), INSERT, skip=("+y",))


def fuse_holder(bm):
    hexagon = circle_points(0.008, 6, math.radians(30))
    loft(bm, [(0.0, hexagon), (-0.003, hexagon)], HOUSING, transform=placed(rot_x=-90))
    cylinder(bm, 0.006, 0.003, 0.016, 24, INSERT, transform=placed(rot_x=90), caps=(False, True))
    box(bm, (-0.004, -0.0162, -0.0006), (0.004, -0.016, 0.0006), HOUSING, skip=("+y",))


def rocker_switch(bm):
    bezel = rounded_rect_points(0.0075, 0.0105, 0.001, 2)
    loft(bm, [(0.0, bezel), (-0.003, bezel)], INSERT, transform=placed(rot_x=-90))
    rocker = rounded_rect_points(0.006, 0.0045, 0.0008, 2)
    loft(bm, [(0.0, rocker), (-0.004, rocker)], INSERT,
         transform=placed(0, -0.003, 0.0045, rot_x=-82))
    loft(bm, [(0.0, rocker), (-0.002, rocker)], INSERT,
         transform=placed(0, -0.003, -0.0045, rot_x=-98))


CONNECTORS = {  # model -> (builder(bm), material slots)
    "XLR3 male": (lambda bm: xlr(bm, 3, True), NEUTRAL),
    "XLR3 female": (lambda bm: xlr(bm, 3, False), NEUTRAL),
    "XLR4 male": (lambda bm: xlr(bm, 4, True), NEUTRAL),
    "XLR4 female": (lambda bm: xlr(bm, 4, False), NEUTRAL),
    "XLR5 male": (lambda bm: xlr(bm, 5, True), NEUTRAL),
    "XLR5 female": (lambda bm: xlr(bm, 5, False), NEUTRAL),
    "etherCON RJ45": (ethercon, NEUTRAL),
    "RJ45 socket": (rj45_socket, NEUTRAL),
    "powerCON TRUE1 inlet": (lambda bm: powercon_true1(bm, True), NEUTRAL),
    "powerCON TRUE1 outlet": (lambda bm: powercon_true1(bm, False), NEUTRAL),
    "powerCON inlet": (lambda bm: powercon(bm, True), ("powercon blue", "connector insert", "contact")),
    "powerCON outlet": (lambda bm: powercon(bm, False), ("powercon grey", "connector insert", "contact")),
    "IEC C14 inlet": (iec_c14_inlet, NEUTRAL),
    "IEC C13 outlet": (iec_c13_outlet, NEUTRAL),
    "Cable gland": (cable_gland, NEUTRAL),
    "Fuse holder": (fuse_holder, NEUTRAL),
    "Rocker switch": (rocker_switch, NEUTRAL),
    "USB A socket": (usb_a_socket, NEUTRAL),
}
