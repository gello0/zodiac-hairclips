"""Generate a zodiac star hair-clip PCB (KiCad 10).

Run with KiCad's bundled Python (run generate_schematic.py first):
  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/generate_board.py sagittarius
  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/generate_board.py scorpio

Builds the rounded star outline, places the parts, draws the constellation in
silkscreen and auto-routes every net with a small two-layer grid router (A*),
then saves hardware/<sign>/<sign>-clip.kicad_pcb.
"""
import heapq, json, math, os, random, sys, uuid
import numpy as np
import pcbnew
from pcbnew import FromMM, VECTOR2I

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signs

CFG = signs.get(sys.argv[1])
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
HW_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hardware")
OUT = os.path.join(HW_DIR, CFG["sign"], f"{CFG['sign']}-clip.kicad_pcb")
LIB = "C:/Program Files/KiCad/10.0/share/kicad/footprints/"
CX, CY = 100.0, 100.0           # board centre on the KiCad page (mm)
SCH_NS = uuid.UUID("6a1f5b2e-8d3c-4c7a-9b10-5a6e2f7d9c01")   # must match generate_schematic.py

# ---------------------------------------------------------------- outline
R_OUT, R_IN = 28.0, 16.2        # star tip radius / notch radius (56 mm across)
TIP_R, NOTCH_R = 3.0, 2.0       # corner rounding

TRACK_W, CLR, EDGE_CLR = 0.25, 0.2, 0.5
VIA_D, VIA_DRILL = 0.6, 0.3
HW = TRACK_W / 2


def P(x, y):
    return VECTOR2I(FromMM(CX + x), FromMM(CY + y))


def unit(v):
    l = math.hypot(*v)
    return (v[0] / l, v[1] / l)


verts = []
for i in range(10):
    a = math.radians(-90 + 36 * i)
    r = R_OUT if i % 2 == 0 else R_IN
    verts.append((r * math.cos(a), r * math.sin(a), TIP_R if i % 2 == 0 else NOTCH_R))

corners = []
for i, (vx, vy, r) in enumerate(verts):
    px, py, _ = verts[i - 1]
    nx, ny, _ = verts[(i + 1) % 10]
    u1, u2 = unit((px - vx, py - vy)), unit((nx - vx, ny - vy))
    th = math.acos(max(-1, min(1, u1[0] * u2[0] + u1[1] * u2[1]))) / 2
    t = r / math.tan(th)
    T1 = (vx + u1[0] * t, vy + u1[1] * t)
    T2 = (vx + u2[0] * t, vy + u2[1] * t)
    b = unit((u1[0] + u2[0], u1[1] + u2[1]))
    C = (vx + b[0] * r / math.sin(th), vy + b[1] * r / math.sin(th))
    m = unit((vx - C[0], vy - C[1]))
    M = (C[0] + m[0] * r, C[1] + m[1] * r)
    corners.append((T1, M, T2, C, r))

poly = []                       # sampled outline for geometry checks
for (T1, M, T2, C, r) in corners:
    a1 = math.atan2(T1[1] - C[1], T1[0] - C[0])
    a2 = math.atan2(T2[1] - C[1], T2[0] - C[0])
    d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    for k in range(9):
        a = a1 + d * k / 8
        poly.append((C[0] + r * math.cos(a), C[1] + r * math.sin(a)))

# ------------------------------------------------------------ constellation
STARS = CFG["stars"]                 # (name, RA, Dec, mag, (anode, cathode), colour) in D1.. order
LINES = CFG["lines"]
STAR_XY = CFG["xy"]

# ---------------------------------------------------------------- board
board = pcbnew.BOARD()
try:
    nc = board.GetDesignSettings().m_NetSettings.GetDefaultNetclass()
    nc.SetTrackWidth(FromMM(TRACK_W)); nc.SetClearance(FromMM(CLR))
    nc.SetViaDiameter(FromMM(VIA_D)); nc.SetViaDrill(FromMM(VIA_DRILL))
except Exception as e:
    print("netclass setup skipped:", e)

for (T1, M, T2, C, r) in corners:
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(P(*T1), P(*M), P(*T2))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1)); board.Add(s)
for i in range(10):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*corners[i][2])); s.SetEnd(P(*corners[(i + 1) % 10][0]))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1)); board.Add(s)

NETS = {}


def net(name):
    if name not in NETS:
        n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); NETS[name] = n
    return NETS[name]


LINE_NET = ["/L0", "/L1", "/L2", "/L3"]
for n in ["GND", "VCC", "/BTN", "/UPDI", "/UTX", "/P0", "/P1", "/P2", "/P3"] + LINE_NET:
    net(n)

# push button sits in one of the two lower arms
BTN_R, BTN_A = signs.button_place(CFG)[0], math.radians(CFG["button_angle"])
BTN_XY = (BTN_R * math.cos(BTN_A), BTN_R * math.sin(BTN_A))

PROG_X, PROG_Y = (3.81, 1.27, -1.27, -3.81), -18.6

# passive footprints and top-arm placement depend on the build's part size
_FPS = {k: v.split(":")[1] for k, v in signs.footprints(CFG["size"]).items()}
R_FP, C_FP, LED_FP = _FPS["R"], _FPS["C"], _FPS["D"]
if CFG["size"] == "1206":                                     # 1206 everywhere
    C1_AT = (0.0, -21.7, 0)                                       # above the chip
    R_AT = [(-4.2, -11.6, 90), (-1.4, -11.6, 90), (1.4, -11.6, 90), (4.2, -11.6, 90)]
else:                                                          # 0805 passives, 0603 or 0805 LEDs
    C1_AT = (-4.9, -14.4, 90)
    R_AT = [(-2.2, -12.0, 90), (0.6, -12.0, 90), (3.4, -12.0, 90), (5.6, -14.6, 90)]

PARTS = [
    # ref, lib, footprint, x, y, rot, back?, value, {pad: net}
    ("U1", "Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm", 0.0, -17.6, 0, False, "ATtiny412-SS",
     {"1": "VCC", "2": "/P0", "3": "/P1", "4": "/P2", "5": "/P3", "6": "/UPDI", "7": "/BTN", "8": "GND"}),
    ("C1", "Capacitor_SMD", C_FP, *C1_AT, False, "100nF", {"1": "VCC", "2": "GND"}),
] + [(f"R{k + 1}", "Resistor_SMD", R_FP, *R_AT[k], False, "47R", {"1": f"/P{k}", "2": f"/L{k}"})
     for k in range(4)] + [
    ("SW1", signs.button(CFG)[0], signs.button(CFG)[1], BTN_XY[0], BTN_XY[1], 180 - CFG["button_angle"] + signs.button_place(CFG)[1], False,
     signs.button(CFG)[3], {"1": "/BTN", "2": "GND"}),
    ("BT1", signs.battery(CFG)[0], signs.battery(CFG)[1], 0.0, 0.0, 0, True, signs.battery(CFG)[3],
     {"1": "VCC", "2": "GND"}),
    # programming pads on the back, 2.54 mm pitch. Seen from the back they read VCC GND RX TX
    # left to right (x is mirrored on the back), matching the USB-serial adapter's pin names.
    ("TP1", "TestPoint", "TestPoint_Pad_D1.5mm", PROG_X[0], PROG_Y, 0, True, "VCC", {"1": "VCC"}),
    ("TP3", "TestPoint", "TestPoint_Pad_D1.5mm", PROG_X[1], PROG_Y, 0, True, "GND", {"1": "GND"}),
    ("TP2", "TestPoint", "TestPoint_Pad_D1.5mm", PROG_X[2], PROG_Y, 0, True, "RX", {"1": "/UPDI"}),
    ("TP4", "TestPoint", "TestPoint_Pad_D1.5mm", PROG_X[3], PROG_Y, 0, True, "TX", {"1": "/UTX"}),
    # JLC builds keep R5 on the front (top arm, above U1) so only the battery holder is on the back
    ("R5", "Resistor_SMD", R_FP,
     0.0, -21.6 if CFG.get("jlc") else -13.2, 0, not CFG.get("jlc"), "470R",
     {"1": "/UPDI", "2": "/UTX"}),
]
for k, star in enumerate(STARS):
    a, c = star[4]
    x, y = STAR_XY[star[0]]
    PARTS.append((f"D{k + 1}", "LED_SMD", LED_FP, x, y, CFG["led_rot"][star[0]], False,
                  signs.led_value(star, CFG["size"]), {"2": LINE_NET[a], "1": LINE_NET[c]}))

FPS = {}
for ref, lib, name, x, y, rot, back, val, pads in PARTS:
    if lib.startswith("@"):                      # project-local footprint library
        libpath = os.path.join(HW_DIR, "lib", lib[1:] + ".pretty")
    else:
        libpath = LIB + lib + ".pretty"
    fp = pcbnew.FootprintLoad(libpath, name)
    fp.SetFPIDAsString(f"{lib.lstrip('@')}:{name}")
    # same UUID scheme as generate_schematic.py, so the footprint links to its symbol
    fp.SetPath(pcbnew.KIID_PATH("/" + str(uuid.uuid5(SCH_NS, f"symbol/{ref}"))))
    fp.SetReference(ref); fp.SetValue(val)
    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
    board.Add(fp)
    if back:
        try:
            fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_TOP_BOTTOM)
        except Exception:
            fp.Flip(fp.GetPosition(), False)
    fp.Reference().SetVisible(False)
    for p in fp.Pads():
        if p.GetNumber() in pads:
            p.SetNet(net(pads[p.GetNumber()]))
    FPS[ref] = fp


def silk_text(txt, x, y, size, back=False, bold=False, angle=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(txt); t.SetPosition(P(x, y))
    t.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS)
    if angle:
        t.SetTextAngleDegrees(angle)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(size * (0.2 if bold else 0.15)))
    if back:
        t.SetMirrored(True)
    board.Add(t)


def silk_line(a, b, w=0.15, layer=pcbnew.F_SilkS):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(layer); s.SetWidth(FromMM(w)); board.Add(s)


for a, b in LINES:                               # constellation lines, kept clear of the LEDs
    (x1, y1), (x2, y2) = STAR_XY[a], STAR_XY[b]
    d = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / d, (y2 - y1) / d

    def cut(name):   # where the line meets this LED's outline (depends on its 0/90 degree turn), plus a gap
        hx, hy = signs.LED_HALF[CFG["size"]]
        if CFG["led_rot"][name]:
            hx, hy = hy, hx
        return min(hx / abs(ux) if ux else 99, hy / abs(uy) if uy else 99) + 0.12
    c1, c2 = cut(a), cut(b)
    if d - c1 - c2 > 0.4:                        # skip lines between stars that nearly touch
        silk_line((x1 + ux * c1, y1 + uy * c1), (x2 - ux * c2, y2 - uy * c2))

_ft = CFG["front_text"]
silk_text(_ft[0], _ft[1], _ft[2], 1.1, bold=True, angle=_ft[3])
for _x, _l in zip(PROG_X, ("VCC", "GND", "RX", "TX")):   # vertical labels under each pad
    silk_text(_l, _x, PROG_Y + 2.55, 0.8, back=True, angle=90)

# back: hair-clip glue band under the battery holder (no copper on the back here)
CLIP_X, CLIP_Y0, CLIP_Y1 = 15.0, 11.3, 15.7
for a, b in [((-CLIP_X, CLIP_Y0), (CLIP_X, CLIP_Y0)), ((CLIP_X, CLIP_Y0), (CLIP_X, CLIP_Y1)),
             ((CLIP_X, CLIP_Y1), (-CLIP_X, CLIP_Y1)), ((-CLIP_X, CLIP_Y1), (-CLIP_X, CLIP_Y0))]:
    silk_line(a, b, 0.15, pcbnew.B_SilkS)
silk_text("< glue hair clip here >", 0, (CLIP_Y0 + CLIP_Y1) / 2, 0.9, back=True)

# back: name and dates moved into the two side arms
ARM_R = 18.8
for txt, a_deg, size in [(CFG["title"], -18, 1.0), (CFG["dates"], 198, 0.8)]:
    a = math.radians(a_deg)
    silk_text(txt, ARM_R * math.cos(a), ARM_R * math.sin(a) + 0.4, size, back=True, bold=True,
              angle=18 if a_deg == -18 else -18)

# ---------------------------------------------------------------- router grid
G = 0.1
X0 = Y0 = -R_OUT - 1
NX = NY = int((2 * R_OUT + 2) / G) + 1
xs = X0 + np.arange(NX) * G
ys = Y0 + np.arange(NY) * G
XX, YY = np.meshgrid(xs, ys)


def poly_mask(pts, X, Y, inflate):
    """cells inside polygon or within `inflate` of its outline"""
    inside = np.zeros(X.shape, bool)
    dmin = np.full(X.shape, np.inf)
    n = len(pts)
    for k in range(n):
        (x1, y1), (x2, y2) = pts[k], pts[(k + 1) % n]
        cond = ((y1 > Y) != (y2 > Y))
        with np.errstate(divide="ignore", invalid="ignore"):
            xint = x1 + (Y - y1) * (x2 - x1) / (y2 - y1)
        inside ^= cond & (X < xint)
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy or 1e-12
        t = np.clip(((X - x1) * dx + (Y - y1) * dy) / L2, 0, 1)
        dmin = np.minimum(dmin, np.hypot(X - (x1 + t * dx), Y - (y1 + t * dy)))
    return inside, dmin


inside, dedge = poly_mask(poly, XX, YY, 0)
owner = np.full((2, NY, NX), -1, np.int32)      # -1 free, k net k, -2 blocked
copper = np.full((2, NY, NX), -1, np.int32)
edge_block = (~inside) | (dedge < EDGE_CLR + HW + 0.05)
owner[:, edge_block] = -2
# keep the back of the clip band free of tracks and vias so the glue sits on a flat surface
clip_band = (np.abs(XX) <= CLIP_X + 0.6) & (YY >= CLIP_Y0 - 0.6) & (YY <= CLIP_Y1 + 0.6)
owner[1, clip_band] = -2
for k in range(len(ys)):
    pass

NETIDX = {n: i for i, n in enumerate(NETS)}
_dummy = [1000]


def win(x0, y0, x1, y1):
    i0 = max(0, int((x0 - X0) / G) - 1); i1 = min(NX, int((x1 - X0) / G) + 2)
    j0 = max(0, int((y0 - Y0) / G) - 1); j1 = min(NY, int((y1 - Y0) / G) + 2)
    return j0, j1, i0, i1


def stamp_owner(l, sl, mask, nid):
    sub = owner[l][sl]
    conflict = mask & (sub != -1) & (sub != nid)
    sub[mask & (sub == -1)] = nid
    sub[conflict] = -2


def stamp_poly(l, pts, nid, inflate_owner):
    xs_ = [p[0] for p in pts]; ys_ = [p[1] for p in pts]
    m = inflate_owner + 0.2
    j0, j1, i0, i1 = win(min(xs_) - m, min(ys_) - m, max(xs_) + m, max(ys_) + m)
    sl = (slice(j0, j1), slice(i0, i1))
    ins, d = poly_mask(pts, XX[sl], YY[sl], 0)
    cu = ins
    stamp_owner(l, sl, ins | (d <= inflate_owner), nid)
    c = copper[l][sl]; c[cu] = nid
    return sl, cu


def seg_mask(sl, a, b, r):
    X, Y = XX[sl], YY[sl]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L2 = dx * dx + dy * dy or 1e-12
    t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / L2, 0, 1)
    return np.hypot(X - (a[0] + t * dx), Y - (a[1] + t * dy)) <= r


def stamp_seg(l, a, b, nid, r_cu, r_own):
    m = r_own + 0.2
    j0, j1, i0, i1 = win(min(a[0], b[0]) - m, min(a[1], b[1]) - m, max(a[0], b[0]) + m, max(a[1], b[1]) + m)
    sl = (slice(j0, j1), slice(i0, i1))
    stamp_owner(l, sl, seg_mask(sl, a, b, r_own), nid)
    c = copper[l][sl]; c[seg_mask(sl, a, b, r_cu)] = nid


PAD_INFL = CLR + HW + 0.08                      # keep track centrelines this far from foreign copper
TRK_INFL = TRACK_W + CLR + 0.08
VIA_INFL = VIA_D / 2 + CLR + HW + 0.08

pads = []                                       # (netname, layers, pts, centre)
for fp in FPS.values():
    for p in fp.Pads():
        layers = []
        if p.IsOnLayer(pcbnew.F_Cu): layers.append(0)
        if p.IsOnLayer(pcbnew.B_Cu): layers.append(1)
        nname = p.GetNetname()
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            c = p.GetPosition(); r = pcbnew.ToMM(p.GetDrillSize().x) / 2
            cx, cy = pcbnew.ToMM(c.x) - CX, pcbnew.ToMM(c.y) - CY
            for l in (0, 1):
                stamp_seg(l, (cx, cy), (cx, cy), -2, 0, r + 0.3 + HW)
            continue
        if nname:
            nid = NETIDX[nname]
        else:
            nid = _dummy[0]; _dummy[0] += 1
        lyr = pcbnew.F_Cu if 0 in layers else pcbnew.B_Cu
        sp = p.GetEffectivePolygon(lyr, pcbnew.ERROR_INSIDE)
        o = sp.Outline(0)
        pts = [(pcbnew.ToMM(o.CPoint(i).x) - CX, pcbnew.ToMM(o.CPoint(i).y) - CY) for i in range(o.PointCount())]
        c = p.GetPosition()
        centre = (pcbnew.ToMM(c.x) - CX, pcbnew.ToMM(c.y) - CY)
        pad_rec = {"net": nname, "nid": nid, "layers": layers, "pts": pts, "centre": centre,
                   "ref": fp.GetReference() + "." + p.GetNumber()}
        for l in layers:
            stamp_poly(l, pts, nid, PAD_INFL)
        pads.append(pad_rec)

# keep edge cells blocked even where pads stamped near them
owner[:, edge_block & (copper[0] == -1) & (copper[1] == -1)] = -2

# ---------------------------------------------------------------- A* router
SQ2 = math.sqrt(2)
MOVES = [(0, 1, 1.0), (1, 0, 1.0), (0, -1, 1.0), (-1, 0, 1.0), (1, 1, SQ2), (1, -1, SQ2), (-1, 1, SQ2), (-1, -1, SQ2)]
VIA_COST = 30.0
BACK_COST = 1.15


def disk_ok(mask, rcells):
    out = mask.copy()
    for dj in range(-rcells, rcells + 1):
        for di in range(-rcells, rcells + 1):
            if dj * dj + di * di <= rcells * rcells:
                out &= np.roll(np.roll(mask, dj, 0), di, 1)
    return out


def route(nid, src_cells, tgt_mask, pas, via_ok):
    """A* from src cells to any tgt cell. pas: (2,NY,NX) bool."""
    tj, ti = np.nonzero(tgt_mask[0] | tgt_mask[1])
    if len(tj) == 0:
        return None
    bj0, bj1, bi0, bi1 = tj.min(), tj.max(), ti.min(), ti.max()
    pasl = [pas[0].tolist(), pas[1].tolist()]
    tgl = [tgt_mask[0].tolist(), tgt_mask[1].tolist()]
    vok = via_ok.tolist()

    def h(j, i):
        dj = 0 if bj0 <= j <= bj1 else min(abs(j - bj0), abs(j - bj1))
        di = 0 if bi0 <= i <= bi1 else min(abs(i - bi0), abs(i - bi1))
        return max(dj, di) + (SQ2 - 1) * min(dj, di)

    g = {}
    came = {}
    heap = []
    for (l, j, i) in src_cells:
        g[(l, j, i)] = 0.0; came[(l, j, i)] = None
        heapq.heappush(heap, (h(j, i), 0.0, l, j, i, -1))
    closed = set()
    while heap:
        f, gc, l, j, i, dirk = heapq.heappop(heap)
        s = (l, j, i)
        if s in closed:
            continue
        closed.add(s)
        if tgl[l][j][i]:
            path = [s]
            while came[path[-1]] is not None:
                path.append(came[path[-1]])
            return path[::-1]
        mult = BACK_COST if l == 1 else 1.0
        for k, (dj, di, c) in enumerate(MOVES):
            nj, ni = j + dj, i + di
            if not (0 <= nj < NY and 0 <= ni < NX) or not pasl[l][nj][ni]:
                continue
            ng = gc + c * mult + (0.4 if dirk >= 0 and k != dirk else 0)
            ns = (l, nj, ni)
            if ng < g.get(ns, 1e18):
                g[ns] = ng; came[ns] = s
                heapq.heappush(heap, (ng + h(nj, ni), ng, l, nj, ni, k))
        if vok[j][i]:
            ns = (1 - l, j, i)
            ng = gc + VIA_COST
            if pasl[1 - l][j][i] and ng < g.get(ns, 1e18):
                g[ns] = ng; came[ns] = s
                heapq.heappush(heap, (ng + h(j, i), ng, 1 - l, j, i, -1))
    return None


def cell_xy(j, i):
    return (X0 + i * G, Y0 + j * G)


def simplify(cells):
    pts = [cells[0]]
    for k in range(1, len(cells) - 1):
        a, b, c = cells[k - 1], cells[k], cells[k + 1]
        if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
            pts.append(b)
    if len(cells) > 1:
        pts.append(cells[-1])
    return pts


def build_route_order(rng):
    order = []
    by_net = {}
    for p in pads:
        if p["net"]:
            by_net.setdefault(p["net"], []).append(p)
    nets = [n for n, ps in by_net.items() if len(ps) > 1]
    # short local nets first, then the LED lines, then power
    pri = {"/P0": 0, "/P1": 0, "/P2": 0, "/P3": 0, "/UPDI": 1, "/UTX": 1, "VCC": 2, "/L0": 3, "/L1": 3, "/L2": 3,
           "/L3": 3, "/BTN": 4, "GND": 5}
    rng.shuffle(nets)
    nets.sort(key=lambda n: pri.get(n, 3) + rng.random() * 0.9)
    return [(n, by_net[n]) for n in nets]


owner0, copper0 = owner.copy(), copper.copy()
result = None
for attempt in range(12):
    rng = random.Random(SEED * 100 + attempt)
    owner[:] = owner0; copper[:] = copper0
    tracks, vias = [], []
    ok = True
    for nname, npads in build_route_order(rng):
        nid = NETIDX[nname]
        # connect pads one at a time to the growing tree, nearest first
        tree = [npads[0]]
        rest = npads[1:]
        while rest:
            def dist_to_tree(p):
                return min(math.hypot(p["centre"][0] - q["centre"][0], p["centre"][1] - q["centre"][1]) for q in tree)
            rest.sort(key=dist_to_tree)
            p = rest.pop(0)
            pas = (owner == -1) | (owner == nid) | (copper == nid)
            # source: this pad's copper cells
            src_mask = np.zeros_like(pas)
            for l in p["layers"]:
                ins, _ = poly_mask(p["pts"], XX, YY, 0)
                src_mask[l] |= ins
            tgt = (copper == nid) & ~src_mask
            for q in rest:                      # not yet connected pads are not targets
                for l in q["layers"]:
                    ins, _ = poly_mask(q["pts"], XX, YY, 0)
                    tgt[l] &= ~ins
            free_both = (owner[0] == -1) & (owner[1] == -1) | (
                ((owner[0] == -1) | (owner[0] == nid)) & ((owner[1] == -1) | (owner[1] == nid)))
            no_cu = (copper[0] == -1) & (copper[1] == -1)
            via_ok = disk_ok(free_both, 2) & disk_ok(no_cu, 5) & ~disk_ok(~inside, 0) & (dedge > EDGE_CLR + VIA_D / 2 + 0.1)
            sj = np.argwhere(src_mask)
            src = [(int(l), int(j), int(i)) for l, j, i in sj]
            path = route(nid, src, tgt, pas, via_ok)
            if path is None:
                print(f"  attempt {attempt}: failed {nname} -> {p['ref']}")
                ok = False
                break
            # split by layer, emit tracks/vias
            runs, cur = [], [path[0]]
            for s in path[1:]:
                if s[0] != cur[-1][0]:
                    runs.append(cur); vias.append((nname, cell_xy(s[1], s[2])))
                    cur = [s]
                else:
                    cur.append(s)
            runs.append(cur)
            for ri, run in enumerate(runs):
                l = run[0][0]
                pts = [cell_xy(j, i) for (j, i) in simplify([(j, i) for (_, j, i) in run])]
                pts = [(x, y) for (x, y) in pts]
                if ri == 0:
                    pts = [p["centre"]] + pts
                for a, b in zip(pts, pts[1:]):
                    if a != b:
                        tracks.append((nname, l, a, b))
                        stamp_seg(l, a, b, nid, HW, TRK_INFL)
            for (vn, (vx, vy)) in vias[-(len(runs) - 1):] if len(runs) > 1 else []:
                for l in (0, 1):
                    stamp_seg(l, (vx, vy), (vx, vy), nid, VIA_D / 2, VIA_INFL)
            tree.append(p)
        if not ok:
            break
    if ok:
        result = (tracks, vias)
        print(f"routed on attempt {attempt}: {len(tracks)} segments, {len(vias)} vias")
        break

if result is None:
    sys.exit("routing failed")

tracks, vias = result
# merge collinear consecutive segments is already done per run; add to board
for nname, l, a, b in tracks:
    t = pcbnew.PCB_TRACK(board)
    t.SetStart(P(*a)); t.SetEnd(P(*b)); t.SetWidth(FromMM(TRACK_W))
    t.SetLayer(pcbnew.F_Cu if l == 0 else pcbnew.B_Cu); t.SetNet(NETS[nname]); board.Add(t)
for nname, (x, y) in vias:
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(P(x, y)); v.SetDrill(FromMM(VIA_DRILL))
    try:
        v.SetWidth(FromMM(VIA_D))
    except TypeError:
        v.SetWidth(pcbnew.F_Cu, FromMM(VIA_D))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(NETS[nname]); board.Add(v)

os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
pcbnew.SaveBoard(OUT, board)
with open(os.path.join(os.path.dirname(os.path.abspath(OUT)), "led_map.json"), "w") as f:
    json.dump({f"D{k + 1}": {"star": s[0], "anode_line": s[4][0], "cathode_line": s[4][1], "mag": s[3],
                             "colour": s[5], "xy_mm": [round(v, 2) for v in STAR_XY[s[0]]]}
               for k, s in enumerate(STARS)}, f, indent=1)
print("saved", OUT)
