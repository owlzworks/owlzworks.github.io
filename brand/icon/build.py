#!/usr/bin/env python3
"""OwlzWorks owl icon — every circle, line, fillet radius and gradient stop is built from φ.

Unit u = radius of one face circle (= 1). Origin = midpoint between the eyes, y points down.
Shapes are combined with boolean ops and rounded with fillets (morphological open/close),
so every corner radius is also a power of φ.

Needs shapely (pip install shapely, in any virtualenv outside this repo).
    python build.py                  → writes the final SVGs next to this file
    python build.py --explorations   → also rewrites the rejected candidates in ../explorations/golden/
    python build.py --deploy         → also rewrites the copies the site uses (favicon, homepage logo,
                                       logo masters, Play icon SVG, owl symbols in the Play header template)
"""
import re
import sys
import math
from pathlib import Path
from shapely.affinity import rotate, scale as stretch
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

PHI = (1 + 5 ** 0.5) / 2
def phi(n): return PHI ** n

HERE = Path(__file__).parent
Q = 256                                     # segments per quarter circle

# ── construction (u) ──────────────────────────────────────────────────────
EYE_X       = PHI / 2                       # eye spacing φ
FACE_R      = 1
PUPIL_R     = 1 / (2 * PHI)                 # pupil diameter 1/φ
LIGHT_R     = PUPIL_R / phi(3)              # main catch-light, sits PUPIL_R/φ up-left of the pupil centre
HEAD_R      = PHI                           # same centres as the eyes → rim 1/φ
CROWN_R     = phi(3)                        # crown arc through both head-circle tops
EAR_O       = (PHI, -PHI)                   # outer ear curve (convex), mirrored per side
EAR_O_R     = phi(-1)
EAR_I       = (PHI / 2, -2 * PHI)           # inner ear curve (concave): touches the head circle at its top
EAR_I_R     = PHI
WING        = (-(PHI / 2 + phi(-1)), PHI / 2 + 1, 1)   # outer edge on the head line, wing 1/φ thick
BELLY       = (-PHI / 2, PHI / 2 + 1, 1)
BOTTOM      = PHI / 2 + 2
LID_H       = PHI
LID_TOP     = BOTTOM - LID_H
LID_X       = phi(-2)
LID_W       = PHI + phi(-2)                 # = 2
LID_RUN     = LID_H / PHI                   # edges rise φ per 1 across (≈58.3°)
BASE_H      = phi(-2)
BASE_X      = WING[0]                       # base starts under the wing centre
BEAK_TOP, BEAK_W, BEAK_H = phi(-4), 2 * phi(-3), 2 * phi(-3)   # kite, widest at BEAK_H/φ² from the top

R_CROWN     = phi(-1)                       # fillets
R_BODY      = phi(-4)
R_EAR       = phi(-4)                       # ear tip
R_BROW      = phi(-5)
R_LID       = phi(-3)
R_LID_IN    = phi(-4)
R_SOFT      = phi(-4)
R_BEAK      = phi(-6)
GAP         = phi(-5)
LINE        = phi(-5)                       # outline width in the dark (line-art) version

# colours
BG_LIGHT    = ("#FFF7E8", "#FBE9CF")
OWL         = ("#A3632F", "#7A4122")
PUPIL, BEAK = "#4A2814", "#8A4A24"
BG_DARK     = ("#1E1A18", "#1E1A18")             # flat: the dark version is one colour on one colour
PAPER, INK = "#FBF6EE", "#1E1A18"


HINGE       = False                         # thin gap between screen and keyboard
LID_LOGO    = 0                             # radius of a round logo cut into the screen back (0 = none)
DARK_GAP    = False                         # dark: draw the laptop separation as the same gap ring as light
EYE         = "dot"                         # eye style: dot | glint | double | crescent | notch | iris | plain | oval | oval-glint | lid | dash | smile
LID_AT      = phi(-2)                       # "lid" eyes: the lid line passes this far above the eye centre (× pupil radius)
DASH_T      = 2 * phi(-3)                   # "dash" eyes: bar thickness (× pupil radius)
DASH_SHAPE  = "bar"                         # bar (round-ended) | ellipse (tapered ends)
BEAK_SHAPE  = "kite"                        # kite (diamond) | caret (ㅅ)
LID_TILT    = 0                             # "lid" eyes: slope of the lid line, outer ends raised (0 = flat)
LIGHT_SIDE  = -1                            # catch-light on the upper left (−1) or upper right (+1) of each pupil
NO_LIGHTS   = False                         # small sizes: drop the catch-lights
MARK_FRAC   = 1 / PHI                       # longer side of the mark as a fraction of the canvas
TUCK        = 0                             # widen the chin opening right of the eye → right rim runs straight down behind the laptop
TUCK_SIDE   = 0                             # x from which the crisp "behind the laptop" cut applies (0 = right half only)
GAZE        = 0                             # move both pupils toward the laptop (down-right) by this distance
SHADE       = "vertical"                    # light-version colouring: vertical | diagonal | lamp | lamp-split | lamp-honey
BG_GLOW     = False                         # light background: soft glow from the same upper-left light
FLAT        = False                         # light: one flat colour (no gradient, pupils and beak the same brown)

# v3 applies the review but keeps v2's ears and eyes: shallower brow V,
# one-radius laptop (base 2/φ³ thick so its round ends match the 1/φ³ corners), light/dark from one shape
VARIANTS = {
    "v2": {},
    "v3": dict(R_BROW=phi(-3), BASE_H=2 * phi(-3), R_LID_IN=phi(-3), DARK_GAP=True),
}
_V3 = VARIANTS["v3"]
def _lid(h, w, slope=PHI, right=PHI / 2 + PHI):
    """screen of height h and top width w, right corner on the head line, edges rising `slope` per 1"""
    run = h / slope
    return dict(LID_H=h, LID_TOP=BOTTOM - h, LID_RUN=run, LID_W=w, LID_X=right - w,
                BASE_X=-(PHI / 2 + 1))                                   # keyboard reaches the belly's left edge
CANDIDATES = {
    "L1": {**_V3, **_lid(2, 5 ** 0.5)},                                   # screen φ+1/φ² tall, √5 wide
    "L2": {**_V3, **_lid(2, 5 ** 0.5), "HINGE": True},
    "L3": {**_V3, **_lid(2, 5 ** 0.5), "HINGE": True, "LID_LOGO": phi(-3)},
    "L4": {**_V3, **_lid(2, 2, slope=PHI ** 2), "HINGE": True},            # more upright (φ²:1 ≈ 69°)
}
# refinements proposed on top of v3 (see proposals/)
PROPOSALS = {
    "P1-small":  {**_V3, "NO_LIGHTS": True, "GAP": phi(-3), "LINE": phi(-3)},   # for 16–32 px
    "P2-bigger": {**_V3, "MARK_FRAC": 2 * phi(-2)},
    "P3-tuck":   {**_V3, "TUCK": phi(-1)},
    "P4-gaze":   {**_V3, "GAZE": phi(-4)},
    "P5-flat":   {**_V3, "FLAT": True},
}
PROPOSALS["P12-small-bigger"] = {**PROPOSALS["P1-small"], "MARK_FRAC": 2 * phi(-2)}
PROPOSALS["ALL"] = {**_V3, "MARK_FRAC": 2 * phi(-2), "TUCK": phi(-1), "GAZE": phi(-4), "FLAT": True}
PROPOSALS["ALL-small"] = {**PROPOSALS["ALL"], "NO_LIGHTS": True, "GAP": phi(-3), "LINE": phi(-3)}
# v4 = v3 + adopted proposals ②③ (bigger mark, right rim tucked); v4-small adds ① for 16–32 px
V4 = {**_V3, "MARK_FRAC": 2 * phi(-2), "TUCK": phi(-1)}
V4_SMALL = {**V4, "NO_LIGHTS": True, "GAP": phi(-3), "LINE": phi(-3)}
VARIANTS.update({"v4": V4, "v4-small": V4_SMALL})
GRADIENTS = {
    "G1-vertical":   {**V4},
    "G2-diagonal":   {**V4, "SHADE": "diagonal"},
    "G3-lamp":       {**V4, "SHADE": "lamp"},
    "G4-lamp-split": {**V4, "SHADE": "lamp-split"},
    "G5-lamp-honey": {**V4, "SHADE": "lamp-honey", "BG_GLOW": True},
    "G6-lamp-split-honey": {**V4, "SHADE": "lamp-honey"},          # G4 + honey beak, plain background
}
VARIANTS.update(CANDIDATES)
VARIANTS.update(PROPOSALS)
VARIANTS.update(GRADIENTS)
# adopted: v4 shape + G6 colouring (lamp light, laptop lit on its own, honey beak)
#          + S1 eyes: round pupils half covered by a lid line that passes pupil/φ² above the centre,
#            outer end raised by slope 1/φ⁴ (8°)
G6 = {**V4, "SHADE": "lamp-honey"}
FINAL = {**G6, "EYE": "lid", "LID_TILT": phi(-4)}
FINAL_SMALL = {**FINAL, "NO_LIGHTS": True, "GAP": phi(-3), "LINE": phi(-3)}     # 16–32 px master
VARIANTS.update({"final": FINAL, "final-small": FINAL_SMALL})
HIGHLIGHTS = {"left": G6, "right": {**G6, "LIGHT_SIDE": 1}}
VARIANTS.update({f"hl-{k}": v for k, v in HIGHLIGHTS.items()})
EYES = {f"E{i}-{name}": {**G6, "EYE": name}
        for i, name in enumerate(("dot", "glint", "double", "crescent", "notch", "iris"), 1)}
VARIANTS.update(EYES)
# second round: calmer eyes (the two catch-lights felt like too much)
EYES2 = {
    "R0-now":         {**G6, "EYE": "double"},
    "R1-plain":       {**G6, "EYE": "plain"},
    "R2-plain-small": {**G6, "EYE": "plain", "PUPIL_R": phi(-3)},
    "R3-glint":       {**G6, "EYE": "glint"},
    "R4-glint-small": {**G6, "EYE": "glint", "PUPIL_R": phi(-3)},
    "R5-oval":        {**G6, "EYE": "oval"},
    "R6-oval-glint":  {**G6, "EYE": "oval-glint"},
    "R7-lid":         {**G6, "EYE": "lid"},
    "R8-smile":       {**G6, "EYE": "smile"},
}
# R7 with the outer ends of the lids raised (a bit fierce): slope 1/φ³, 1/φ², 1/φ
EYES2.update({f"R7{c}-lid-tilt": {**G6, "EYE": "lid", "LID_TILT": phi(-n)} for c, n in (("a", 3), ("b", 2), ("c", 1))})
# third round: the "-ㅅ-" face — flat, deadpan eyes (R7a read as too angry)
_T4 = phi(-4)        # 8° tilt, gentler than R7a's 13°
EYES3 = {
    "S0-R7a":        {**G6, "EYE": "lid", "LID_TILT": phi(-3)},
    "S1-lid-soft":   {**G6, "EYE": "lid", "LID_TILT": _T4},
    "S2-half":       {**G6, "EYE": "lid", "LID_AT": 0},
    "S3-half-soft":  {**G6, "EYE": "lid", "LID_AT": 0, "LID_TILT": _T4},
    "S4-dash":       {**G6, "EYE": "dash"},
    "S5-dash-bold":  {**G6, "EYE": "dash", "DASH_T": 2 * phi(-2)},
    "S6-dash-soft":  {**G6, "EYE": "dash", "DASH_T": 2 * phi(-2), "LID_TILT": _T4},
    "S7-dash-caret": {**G6, "EYE": "dash", "BEAK_SHAPE": "caret"},
    "S8-half-caret": {**G6, "EYE": "lid", "LID_AT": 0, "BEAK_SHAPE": "caret"},
}
# S6 (bold dash) at other angles; negative = outer ends lowered
_S6 = {**G6, "EYE": "dash", "DASH_T": 2 * phi(-2)}
for _name, _slope in (("T0-0", 0), ("T1-3", phi(-6)), ("T2-5", phi(-5)), ("T3-8", phi(-4)), ("T4-10", 2 * phi(-5)),
                      ("T5-13", phi(-3)), ("T6-21", phi(-2)), ("T7-minus5", -phi(-5)), ("T8-minus8", -phi(-4))):
    EYES3[_name] = {**_S6, "LID_TILT": _slope}
# the 8° bar looked jagged at low resolution: sturdier versions of the same eye
_T8 = {**_S6, "LID_TILT": phi(-4)}
EYES3.update({
    "U1-now":     {**_T8},
    "U2-thick":   {**_T8, "DASH_T": 1},
    "U3-big":     {**_T8, "PUPIL_R": phi(-2)},
    "U4-ellipse": {**_T8, "DASH_T": 1, "DASH_SHAPE": "ellipse"},
})
VARIANTS.update(EYES2)
VARIANTS.update(EYES3)
VARIANTS.update({f"hl-{k}": v for k, v in HIGHLIGHTS.items()})
DEFAULTS = {k: v for k, v in dict(globals()).items() if k.isupper()}


def use(variant):
    """switch the module-level constants to a variant and rebuild the geometry"""
    global G, X0, Y0, X1, Y1, W, H, LIGHT_R
    globals().update(DEFAULTS)
    globals().update(VARIANTS[variant])
    LIGHT_R = PUPIL_R / phi(3)
    G = geometry()
    X0, Y0, X1, Y1 = G["bounds"]
    W, H = X1 - X0, Y1 - Y0


def C(x, y, r): return Point(x, y).buffer(r, quad_segs=Q)
def close_(g, r): return g.buffer(r, quad_segs=Q).buffer(-r, quad_segs=Q)   # rounds concave corners
def open_(g, r): return g.buffer(-r, quad_segs=Q).buffer(r, quad_segs=Q)    # rounds convex corners


def circle_intersections(c1, r1, c2, r2):
    (x1, y1), (x2, y2) = c1, c2
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    a = (d * d + r1 * r1 - r2 * r2) / (2 * d)
    h = math.sqrt(max(r1 * r1 - a * a, 0))
    mx, my = x1 + a * dx / d, y1 + a * dy / d
    return [(mx - h * dy / d, my + h * dx / d), (mx + h * dy / d, my - h * dx / d)]


def ear_tip(sx):
    """where the outer and inner ear curves cross (before the tip is rounded)"""
    pts = circle_intersections((sx * EAR_O[0], EAR_O[1]), EAR_O_R, (sx * EAR_I[0], EAR_I[1]), EAR_I_R)
    return min(pts, key=lambda p: p[1])


def geometry():
    e = EYE_X
    head = C(-e, 0, HEAD_R).union(C(e, 0, HEAD_R))
    crown_cy = -HEAD_R + math.sqrt(CROWN_R ** 2 - e * e)
    crown = C(0, crown_cy, CROWN_R).intersection(box(-e, -9, e, 0))
    head = head.union(crown)
    ears = []
    for sx in (-1, 1):
        # hull to the point where the inner curve touches the head top, so it flows into the crown
        reach = unary_union([C(sx * EAR_O[0], EAR_O[1], EAR_O_R), C(sx * e, -HEAD_R, 1e-3)]).convex_hull
        ear = reach.difference(C(sx * EAR_I[0], EAR_I[1], EAR_I_R))
        ears.append(open_(ear, R_EAR))
    top = unary_union([head, *ears])
    crown_zone = box(-(e + EAR_O_R), -9, e + EAR_O_R, -1)          # fillet the crown/ear joins only
    top = top.union(close_(top, R_CROWN).intersection(crown_zone))
    body = close_(unary_union([top, C(*WING)]), R_BODY)

    lid = Polygon([(LID_X, LID_TOP), (LID_X + LID_W, LID_TOP),
                   (LID_X + LID_W - LID_RUN, BOTTOM), (LID_X - LID_RUN, BOTTOM)])
    base = box(BASE_X + BASE_H / 2, BOTTOM - BASE_H, LID_X + LID_W - LID_RUN - 0.5, BOTTOM) \
        .union(C(BASE_X + BASE_H / 2, BOTTOM - BASE_H / 2, BASE_H / 2))
    lid = open_(lid, R_LID)
    if HINGE:
        base = open_(base.difference(lid.buffer(GAP, quad_segs=Q)), phi(-5))
        laptop = unary_union([lid, base])
    else:
        laptop = close_(unary_union([lid, base]), R_LID_IN)
    if LID_LOGO:
        c = lid.centroid
        laptop = laptop.difference(C(c.x, c.y, LID_LOGO))

    face = close_(unary_union([C(-e, 0, FACE_R), C(e, 0, FACE_R), box(-e, 0, e + TUCK, BOTTOM), C(*BELLY)]), R_BROW)
    clearance = laptop.buffer(GAP, quad_segs=Q)
    owl = open_(body.difference(face).difference(clearance), R_SOFT)
    if TUCK:      # right rim: cut by the laptop after softening, so it keeps an even gap and reads as "behind"
        crisp = open_(open_(body.difference(face), R_SOFT).difference(clearance), phi(-6))
        side = box(TUCK_SIDE, -9, 9, 9)
        owl = unary_union([owl.difference(side), crisp.intersection(side)])
    silhouette = close_(unary_union([body, face.intersection(box(-9, -9, 9, BOTTOM)), laptop]), R_SOFT)

    gz = GAZE / math.sqrt(2)
    pr, k = PUPIL_R, 1 / math.sqrt(2)
    EMPTY = Point(0, 0).buffer(0)
    eyes, pupils, lights = [], [], []
    for sx in (-1, 1):
        cx, cy = sx * e + gz, gz
        def at(dist, side=LIGHT_SIDE, up=-1):          # a point `dist` from the eye centre, diagonally
            return cx + side * k * dist, cy + up * k * dist
        eye = pupil = C(cx, cy, pr)
        if EYE == "dot":            # one dot, 1/φ³ of the pupil, at pupil/φ from the centre
            light = C(*at(pr / PHI), LIGHT_R)
        elif EYE == "glint":        # smaller (1/φ⁴) and closer to the rim
            light = C(*at(pr * (1 - phi(-3))), pr * phi(-4))
        elif EYE == "double":       # main dot + a small second one (1/φ⁵) on the opposite side
            light = C(*at(pr / PHI), LIGHT_R).union(C(*at(pr / PHI, -LIGHT_SIDE, 1), pr * phi(-5)))
        elif EYE == "crescent":     # arc of light: circle r pupil/φ shifted pupil/φ³, minus the unshifted one
            light = open_(C(*at(pr * phi(-3)), pr / PHI).difference(C(cx, cy, pr / PHI)), pr * phi(-6))
        elif EYE == "notch":        # light sits on the rim and bites into the pupil (r = pupil/φ²)
            light = C(*at(pr), pr * phi(-2))
        elif EYE == "iris":         # honey iris, dark pupil pupil/φ, dot on the pupil's rim
            pupil = C(cx, cy, pr / PHI)
            light = C(*at(pr / PHI), LIGHT_R)
        elif EYE == "plain":        # no catch-light at all
            light = EMPTY
        elif EYE in ("oval", "oval-glint"):   # tall golden ellipse (1 : φ), same area as the round pupil
            eye = pupil = stretch(pupil, xfact=1 / math.sqrt(PHI), yfact=math.sqrt(PHI))
            light = EMPTY if EYE == "oval" else C(cx + LIGHT_SIDE * pr * phi(-2), cy - pr / PHI, pr * phi(-4))
        elif EYE == "lid":          # half-lidded: the top of the pupil is cut by the lid line, which passes
            y0, far = cy - pr * LID_AT, 2 * pr          # LID_AT above the centre; LID_TILT raises its outer end
            lid_line = Polygon([(cx - far, y0 + LID_TILT * sx * far), (cx + far, y0 - LID_TILT * sx * far),
                                (cx + far, cy - 9), (cx - far, cy - 9)])
            eye = pupil = open_(pupil.difference(lid_line), pr * phi(-3))
            light = EMPTY
        elif EYE == "dash":         # "- -": a round-ended bar as wide as the pupil; LID_TILT raises its outer end
            t = pr * DASH_T
            hw = pr - t / 2
            if DASH_SHAPE == "ellipse":
                eye = pupil = rotate(stretch(C(cx, cy, pr), yfact=DASH_T / 2), -sx * math.degrees(math.atan(LID_TILT)), origin=(cx, cy))
            else:
                eye = pupil = LineString([(cx - hw, cy + LID_TILT * sx * hw), (cx + hw, cy - LID_TILT * sx * hw)]).buffer(t / 2, quad_segs=Q)
            light = EMPTY
        elif EYE == "smile":        # closed, smiling: upper half of a ring, stroke 2/φ³ of the pupil
            t = pr * 2 * phi(-3)
            ring = C(cx, cy + pr / 2, pr).difference(C(cx, cy + pr / 2, pr - t))
            eye = pupil = open_(ring.intersection(box(cx - 2 * pr, cy - 2 * pr, cx + 2 * pr, cy + pr / 2)), t * 0.49)
            light = EMPTY
        if NO_LIGHTS:
            light = EMPTY
        eyes.append(eye); pupils.append(pupil); lights.append(light)
    eyes, pupils, lights = unary_union(eyes), unary_union(pupils), unary_union(lights)
    kite = Polygon([(0, BEAK_TOP), (BEAK_W / 2, BEAK_TOP + BEAK_H * phi(-2)),
                    (0, BEAK_TOP + BEAK_H), (-BEAK_W / 2, BEAK_TOP + BEAK_H * phi(-2))])
    beak = kite.buffer(-R_BEAK, join_style="mitre").buffer(R_BEAK, quad_segs=Q)   # round the corners, keep the size
    if BEAK_SHAPE == "caret":       # "ㅅ": two strokes from the top, width BEAK_W, height BEAK_W/φ, stroke BEAK_W/φ³
        t = BEAK_W * phi(-3)
        top = BEAK_TOP + t / 2
        beak = LineString([(-BEAK_W / 2 + t / 2, top + BEAK_W / PHI - t), (0, top), (BEAK_W / 2 - t / 2, top + BEAK_W / PHI - t)]) \
            .buffer(t / 2, quad_segs=Q, join_style="round")
    return dict(owl=owl, laptop=laptop, face=face.intersection(silhouette), silhouette=silhouette,
                eyes=eyes, pupils=pupils, lights=lights, beak=beak, bounds=unary_union([owl, laptop]).bounds)


def d(g, tol=0.0003):
    g = g.simplify(tol)
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty:          # drop stray lines/points from boolean ops
            continue
        for ring in [p.exterior, *p.interiors]:
            out.append("M" + " ".join(f"{x:.4f} {y:.4f}" for x, y in list(ring.coords)[:-1]) + "Z")
    return "".join(out)


G = X0 = Y0 = X1 = Y1 = W = H = None


AMBER, MID, DEEP = "#C2803C", "#96572A", "#6B381C"       # lit → body → shadow
HONEY = "#E0A040"                                         # accent (beak) for the honey variant
LIGHT_AT = (-PHI, -PHI)                                   # light source = centre of the left ear circle


def _stops(stops):
    return "".join(f'<stop offset="{o:.3f}" stop-color="{c}"/>' for o, c in stops)


def flat_shape():
    """light-style owl as one solid shape (for one-colour use)"""
    return unary_union([G["owl"], G["laptop"], G["eyes"].difference(G["lights"]), G["beak"]])


def eyes_d():
    return d(G["pupils"].difference(G["lights"]))


def owl_light(pid, eyes=None):
    """`eyes` replaces the eye markup (used by the blinking mark)"""
    if FLAT:
        return f'<path fill="{OWL[1]}" fill-rule="evenodd" d="{d(flat_shape())}"/>'
    u = 'gradientUnits="userSpaceOnUse"'
    body, lap, beak = f"url(#{pid}-owl)", f"url(#{pid}-owl)", BEAK
    if SHADE == "vertical":
        defs = (f'<linearGradient id="{pid}-owl" {u} x1="0" y1="{Y0:.3f}" x2="0" y2="{Y1:.3f}">'
                + _stops([(0, OWL[0]), (1, OWL[1])]) + '</linearGradient>')
    elif SHADE == "diagonal":     # light falls along the laptop's own tilt (φ : 1), mid stop at 1/φ
        run = H / PHI / 2
        defs = (f'<linearGradient id="{pid}-owl" {u} x1="{-run:.3f}" y1="{Y0:.3f}" x2="{run:.3f}" y2="{Y1:.3f}">'
                + _stops([(0, AMBER), (phi(-1), MID), (1, DEEP)]) + '</linearGradient>')
    else:                         # lamp: radial light from the upper left, radius φ⁴, mid stop at 1/φ²
        defs = (f'<radialGradient id="{pid}-owl" {u} cx="{LIGHT_AT[0]:.3f}" cy="{LIGHT_AT[1]:.3f}" r="{phi(4):.3f}">'
                + _stops([(0, AMBER), (phi(-2), MID), (1, DEEP)]) + '</radialGradient>')
        if SHADE in ("lamp-split", "lamp-honey"):      # the laptop catches the light on its own
            lx0, ly0, lx1, ly1 = G["laptop"].bounds
            run = (ly1 - ly0) / PHI / 2
            cx = (lx0 + lx1) / 2
            defs += (f'<linearGradient id="{pid}-lap" {u} x1="{cx - run:.3f}" y1="{ly0:.3f}" x2="{cx + run:.3f}" y2="{ly1:.3f}">'
                     + _stops([(0, AMBER), (phi(-1), MID), (1, DEEP)]) + '</linearGradient>')
            lap = f"url(#{pid}-lap)"
        if SHADE == "lamp-honey":
            beak = HONEY
    return (f'<defs>{defs}</defs>'
            f'<path fill="{body}" fill-rule="evenodd" d="{d(G["owl"])}"/>'
            f'<path fill="{lap}" d="{d(G["laptop"])}"/>'
            + (f'<path fill="{HONEY}" fill-rule="evenodd" d="{d(G["eyes"].difference(G["pupils"]).difference(G["lights"]))}"/>' if EYE == "iris" else "") +
            (eyes or f'<path fill="{PUPIL}" fill-rule="evenodd" d="{eyes_d()}"/>') +
            f'<path fill="{beak}" d="{d(G["beak"])}"/>')


def mono_shape():
    """Dark / one-colour version as a single shape: everything that is not paper is a hole.
    Lines (face outline, laptop gap), pupils and beak are cut out; the catch-lights stay solid."""
    lap = G["laptop"]
    if DARK_GAP:     # same gap ring as the light version
        filled = unary_union([Polygon(p.exterior) for p in getattr(lap, "geoms", [lap])])
        gap = lap.buffer(GAP, quad_segs=Q).union(filled).difference(lap)
    else:
        gap = lap.boundary.buffer(LINE / 2, quad_segs=Q)
    face_line = G["face"].boundary.buffer(LINE / 2, quad_segs=Q).difference(lap)
    shape = G["silhouette"].difference(face_line).difference(gap)
    shape = shape.difference(G["eyes"].difference(G["lights"])).difference(G["beak"])
    return shape


def owl_dark():
    return f'<path fill="{PAPER}" fill-rule="evenodd" d="{d(mono_shape())}"/>'


def mark_mono():
    """single-colour mark on transparent background (colour follows CSS `color`)"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0:.4f} {Y0:.4f} {W:.4f} {H:.4f}" width="{W * 200:.0f}" height="{H * 200:.0f}">
<!-- OwlzWorks owl · one-colour mark (holes are transparent, colour = CSS color) · source: brand/icon/build.py -->
<path fill="currentColor" fill-rule="evenodd" d="{d(mono_shape())}"/>
</svg>
'''


def mark_flat():
    """light-style owl in one flat colour on transparent background (print, engraving, embroidery)"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0:.4f} {Y0:.4f} {W:.4f} {H:.4f}" width="{W * 200:.0f}" height="{H * 200:.0f}">
<!-- OwlzWorks owl · flat one-colour mark · source: brand/icon/build.py -->
<path fill="{OWL[1]}" fill-rule="evenodd" d="{d(flat_shape())}"/>
</svg>
'''


def place(size):
    """larger side of the mark = canvas/φ, centred"""
    s = size * MARK_FRAC / max(W, H)
    return f"translate({size / 2 - (X0 + W / 2) * s:.3f} {size / 2 - (Y0 + H / 2) * s:.3f}) scale({s:.4f})"


def icon(theme, size=1024, rounded=False):
    bg = BG_LIGHT if theme == "light" else BG_DARK
    rx = f' rx="{size * phi(-3):.1f}"' if rounded else ""
    art = owl_light(theme) if theme == "light" else owl_dark()
    if theme == "light" and BG_GLOW:     # glow centred (1/φ², 1/φ³) of the canvas
        bg_def = (f'<radialGradient id="{theme}-bg" cx="{phi(-2):.3f}" cy="{phi(-3):.3f}" r="1">'
                  + _stops([(0, "#FFFBF0"), (phi(-1), "#FCEBD0"), (1, "#F6DCB4")]) + '</radialGradient>')
    else:
        bg_def = (f'<linearGradient id="{theme}-bg" x1="0" y1="0" x2="0" y2="1">'
                  + _stops([(0, bg[0]), (1, bg[1])]) + '</linearGradient>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
<!-- OwlzWorks owl · mark = {MARK_FRAC:.3f} × canvas{" · corner = canvas/φ³" if rounded else ""} · source: brand/icon/build.py -->
<defs>{bg_def}</defs>
<rect width="{size}" height="{size}"{rx} fill="url(#{theme}-bg)"/>
<g transform="{place(size)}">{art}</g>
</svg>
'''


def mark():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0:.4f} {Y0:.4f} {W:.4f} {H:.4f}" width="{W * 200:.0f}" height="{H * 200:.0f}">
<!-- OwlzWorks owl mark (transparent) · 1 unit = face-circle radius · source: brand/icon/build.py -->
{owl_light("m")}
</svg>
'''


# Blinking: eye frames that share the final eyes' 8° tilt, from most open to shut
BLINK_FRAMES = {
    "s1": FINAL,                                                     # half-lidded (lid 1/φ² above the centre) — the icon's eyes
    "s3": {**G6, "EYE": "lid", "LID_AT": 0, "LID_TILT": phi(-4)},    # half moon (lid at the centre)
    "s6": {**G6, "EYE": "dash", "DASH_T": 2 * phi(-2), "LID_TILT": phi(-4)},   # bar (shut)
}


def _timeline(rest, other, moments, mid=None, step=0.05):
    """rest frame, then at each (time, hold) show `other` for `hold` seconds, passing through `mid` on the way"""
    out = [(0, rest)]
    for t, hold in moments:
        if mid:
            out += [(t, mid), (t + step, other), (t + step + hold, mid), (t + 2 * step + hold, rest)]
        else:
            out += [(t, other), (t + hold, rest)]
    return out


_BLINKS = [(2.6, 0.12), (5.0, 0.11), (5.3, 0.10)]          # one blink, later two in a row
BLINK = {   # name: (cycle seconds, timeline)
    "D1": (6.0, _timeline("s1", "s6", _BLINKS)),                         # half-lidded, blinks shut
    "D2": (6.0, _timeline("s3", "s6", _BLINKS)),                         # half moon, blinks shut
    "D3": (6.0, _timeline("s1", "s6", _BLINKS, mid="s3")),               # half-lidded, lid passes the half moon
    "D4": (7.0, _timeline("s6", "s1", [(3.0, 0.9), (4.1, 0.5)], mid="s3")),   # shut, opens for a look
}


def mark_blink(name):
    """Animated mark: the eyes step through BLINK_FRAMES on a timeline.
    The animation is CSS inside the SVG, so it also runs when the file is used as an <img>."""
    cycle, timeline = BLINK[name]
    rest = timeline[0][1]
    used = [f for f in BLINK_FRAMES if any(f == g for _, g in timeline)]
    paths = {}
    for f in used:
        VARIANTS["blink-frame"] = BLINK_FRAMES[f]
        use("blink-frame")
        paths[f] = eyes_d()
    css = f".f{{animation:{cycle}s step-end infinite}}"
    for f in used:
        keys = " ".join(f"{t / cycle * 100:.2f}%{{opacity:{int(g == f)}}}" for t, g in timeline)
        css += f".{f}{{opacity:{int(f == rest)};animation-name:k-{f}}}@keyframes k-{f}{{{keys}}}"
    css += "@media (prefers-reduced-motion:reduce){.f{animation:none}}"
    eyes = "".join(f'<path class="f {f}" fill="{PUPIL}" fill-rule="evenodd" d="{paths[f]}"/>' for f in used)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{X0:.4f} {Y0:.4f} {W:.4f} {H:.4f}" width="{W * 200:.0f}" height="{H * 200:.0f}">
<!-- OwlzWorks owl mark, blinking ({name}: {" / ".join(used)}) · source: brand/icon/build.py -->
<style>{css}</style>
{owl_light("m", eyes)}
</svg>
'''


def construction(size=1024):
    s = size * MARK_FRAC / max(W, H)
    gold = "#C8962E"
    thin = f'fill="none" stroke="{gold}" stroke-width="{1.3 / s:.4f}"'
    dash = f'{thin} stroke-dasharray="{6 / s:.3f} {5 / s:.3f}"'
    e = EYE_X
    out = []
    def circ(x, y, r, st=thin): out.append(f'<circle cx="{x:.4f}" cy="{y:.4f}" r="{r:.4f}" {st}/>')
    for sx in (-1, 1):
        circ(sx * e, 0, HEAD_R); circ(sx * e, 0, FACE_R); circ(sx * e, 0, PUPIL_R)
        circ(sx * EAR_O[0], EAR_O[1], EAR_O_R); circ(sx * EAR_I[0], EAR_I[1], EAR_I_R, dash)
    circ(0, -HEAD_R + math.sqrt(CROWN_R ** 2 - e * e), CROWN_R, dash)
    circ(*WING); circ(*BELLY, dash)
    def hline(y): out.append(f'<line x1="{X0 - .3:.3f}" x2="{X1 + .3:.3f}" y1="{y:.4f}" y2="{y:.4f}" {thin} opacity=".5"/>')
    def vline(x): out.append(f'<line y1="{Y0 - .3:.3f}" y2="{Y1 + .3:.3f}" x1="{x:.4f}" x2="{x:.4f}" {thin} opacity=".5"/>')
    for y in (0, -HEAD_R, LID_TOP, BOTTOM - BASE_H, BOTTOM): hline(y)
    for x in (0, -e, e): vline(x)
    out.append(f'<rect x="{X0:.4f}" y="{Y0:.4f}" width="{W:.4f}" height="{H:.4f}" {thin}/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">
<rect width="{size}" height="{size}" fill="#FFFBF2"/>
<g transform="{place(size)}"><g opacity=".38">{owl_light("c")}</g>
<defs><clipPath id="frame"><rect x="-3.4" y="-3.3" width="6.8" height="6.6"/></clipPath></defs>
<g clip-path="url(#frame)">{"".join(out)}</g></g>
</svg>
'''


def write_final():
    use("final")
    files = {
        "icon-light.svg": icon("light"),
        "icon-dark.svg": icon("dark"),
        "icon-light-rounded.svg": icon("light", rounded=True),
        "icon-dark-rounded.svg": icon("dark", rounded=True),
        "mark.svg": mark(),
        "mark-flat.svg": mark_flat(),
        "mark-mono.svg": mark_mono(),
        "construction.svg": construction(),
    }
    size = f"{W:.4f} × {H:.4f} u"
    use("final-small")
    files["icon-small-light.svg"] = icon("light", rounded=True)
    files["icon-small-dark.svg"] = icon("dark", rounded=True)
    for name, text in files.items():
        (HERE / name).write_text(text)
    print(f"final: mark {size} · wrote {len(files)} files")


def logo_master(shape, color, label, size=1254):
    """one-colour logo on a square transparent canvas (the assets/owl_logo_master_* files)"""
    s = size * 0.8 / max(W, H)
    tx, ty = size / 2 - (X0 + W / 2) * s, size / 2 - (Y0 + H / 2) * s
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" aria-label="OwlzWorks 부엉이 로고 — {label}">
<!-- OwlzWorks owl · one-colour logo master ({label}), transparent background · source: brand/icon/build.py -->
<path transform="translate({tx:.3f} {ty:.3f}) scale({s:.4f})" fill="{color}" fill-rule="evenodd" d="{d(shape)}"/>
</svg>
'''


def header_symbols():
    """<symbol>s for google-play/source/header.html: #owl for light backgrounds, #owl-dark for dark ones.
    The dark one is drawn small on the laptop lid, so it uses the small master (thicker lines)."""
    use("final")
    vb = f'viewBox="{X0:.4f} {Y0:.4f} {W:.4f} {H:.4f}"'
    light = f'<symbol id="owl" {vb}><path fill="currentColor" fill-rule="evenodd" d="{d(flat_shape())}"/></symbol>'
    use("final-small")
    dark = f'<symbol id="owl-dark" {vb}><path fill="currentColor" fill-rule="evenodd" d="{d(mono_shape())}"/></symbol>'
    return f'<svg width="0" height="0" style="position:absolute">{light}{dark}</svg>'


def write_deploy():
    site = HERE.parent.parent
    header = site / "brand" / "google-play" / "source" / "header.html"
    files = {header: re.sub(r"(<!-- OWL-SYMBOLS -->).*?(<!-- /OWL-SYMBOLS -->)",
                            lambda m: m.group(1) + header_symbols() + m.group(2), header.read_text(), flags=re.S)}
    use("final")
    files.update({
        site / "assets" / "logo.svg": mark(),
        site / "assets" / "owl_logo_master_black.svg": logo_master(flat_shape(), "#000000", "black, 밝은 배경용"),
        site / "assets" / "owl_logo_master_white.svg": logo_master(mono_shape(), "#FFFFFF", "white, 어두운 배경용"),
        site / "brand" / "google-play" / "developer-icon.svg": icon("light"),
    })
    use("final-small")
    files[site / "assets" / "favicon.svg"] = icon("light", rounded=True)
    for path, text in files.items():
        path.write_text(text)
    print("deploy: " + ", ".join(str(p.relative_to(site)) for p in files))


def write_explorations():
    out = HERE.parent / "explorations" / "golden"
    for folder, group in (("laptop", CANDIDATES), ("proposals", PROPOSALS)):
        for variant in group:
            use(variant)
            for theme in ("light", "dark"):
                (out / folder / f"{variant}-{theme}.svg").write_text(icon(theme, rounded=True))
    for variant in GRADIENTS:
        use(variant)
        (out / "gradient" / f"{variant}.svg").write_text(icon("light", rounded=True))
    (out / "highlight").mkdir(exist_ok=True)
    for name in HIGHLIGHTS:
        use(f"hl-{name}")
        for theme in ("light", "dark"):
            (out / "highlight" / f"{name}-{theme}.svg").write_text(icon(theme, rounded=True))
    for folder, group in (("eyes", EYES), ("eyes2", EYES2), ("eyes3", EYES3)):
        (out / folder).mkdir(exist_ok=True)
        for variant in group:
            use(variant)
            for theme in ("light", "dark"):
                (out / folder / f"{variant}-{theme}.svg").write_text(icon(theme, rounded=True))
    (out / "blink").mkdir(exist_ok=True)
    for name in BLINK:
        (out / "blink" / f"mark-blink-{name}.svg").write_text(mark_blink(name))
    for f, cfg in BLINK_FRAMES.items():
        VARIANTS["blink-frame"] = cfg
        use("blink-frame")
        (out / "blink" / f"frame-{f}.svg").write_text(mark())
    for variant, sfx in (("v2", ""), ("v3", "-v3")):
        use(variant)
        for theme in ("light", "dark"):
            (out / f"icon-{theme}{sfx}.svg").write_text(icon(theme))
            (out / f"icon-{theme}-rounded{sfx}.svg").write_text(icon(theme, rounded=True))
    print(f"explorations: rewrote {out}")


if __name__ == "__main__":
    write_final()
    if "--explorations" in sys.argv:
        write_explorations()
    if "--deploy" in sys.argv:
        write_deploy()
