"""Find the biggest constellation layout that fits a star board.

  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/fit_layout.py capricorn

Searches scale, offset and rotation of the projected constellation, the button
side and where the front text goes, and keeps every LED (with its automatic
0/90 degree turn) inside the board, off its neighbours and clear of the chip,
resistors, button and text. Prints the best settings to paste into signs.py.
"""
import math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signs

R_OUT, R_IN = 28.0, 16.2
EDGE = 0.8
STAR = [((R_OUT if i % 2 == 0 else R_IN) * math.cos(math.radians(-90 + 36 * i)),
         (R_OUT if i % 2 == 0 else R_IN) * math.sin(math.radians(-90 + 36 * i))) for i in range(10)]
SEGS = [(STAR[i], STAR[(i + 1) % 10]) for i in range(10)]

# front keep-outs: chip + resistors + capacitor in the top arm (depends on part size)
TOP_BOXES = {"1206": (-6.4, -25.0, 6.4, -8.4), "0805": (-6.4, -25.0, 6.9, -9.4), "0603": (-6.4, -25.0, 6.9, -9.4)}
TEXTS = {"bottom": (0.0, 14.0, 0), "left": (-18.4, -5.4, 18), "right": (18.4, -5.4, -18)}


def inside(p):
    c = False
    for (x1, y1), (x2, y2) in SEGS:
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < x1 + (p[1] - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def dseg(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def box_ok(b):
    x0, y0, x1, y1 = b
    pts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1), ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1),
           (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)]
    for p in pts:
        if not inside(p) or min(dseg(p, a, b2) for a, b2 in SEGS) < EDGE:
            return False
    for v in STAR[1::2]:                      # a notch corner poking into the box
        if x0 - EDGE < v[0] < x1 + EDGE and y0 - EDGE < v[1] < y1 + EDGE:
            return False
    return True


def overlap(a, b, gap=0.0):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def text_boxes(t, label):
    x, y, ang = t
    L = len(label) * 1.0 + 1.0
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    out = []
    for k in range(-3, 4):
        px, py = x + c * L * k / 6, y - s * L * k / 6
        out.append((px - 1.0, py - 1.0, px + 1.0, py + 1.0))
    return out


def feasible(cfg_base, scale, tx, ty, rot, btn, text):
    xy = signs.project(cfg_base["stars"], scale, tx, ty, rot)
    size = cfg_base.get("size", "0805")
    TOP_BOX = TOP_BOXES[size]
    rots = signs.led_rotations(xy, size)
    hx, hy = signs.LED_HALF[size]
    boxes = []
    for n, (x, y) in xy.items():
        a, b = (hx, hy) if rots[n] == 0 else (hy, hx)
        boxes.append((x - a, y - b, x + a, y + b))
    for i, b in enumerate(boxes):
        if overlap(b, TOP_BOX):
            return False
        for b2 in boxes[:i]:
            if overlap(b, b2, 0.3):
                return False
    bx, by = 18.6 * math.cos(math.radians(btn)), 18.6 * math.sin(math.radians(btn))
    bb = (bx - 5.8, by - 5.8, bx + 5.8, by + 5.8)
    tb = text_boxes(TEXTS[text], cfg_base["title"])
    for b in boxes:
        if overlap(b, bb) or any(overlap(b, t) for t in tb):
            return False
        if not box_ok(b):
            return False
    if text == "bottom" and btn in (54, 126):   # bottom text clashes with nothing else; fine
        pass
    return True


def search(sign):
    base = signs.SIGNS[sign]
    best = None
    for btn in (126, 54):
        for text in ("left", "right", "bottom"):
            for rot in range(-30, 31, 5):
                # scan from big to small: shrinking can push close stars into each other,
                # so the fit is not monotonic in scale and a binary search would miss it
                found = None
                for k in range(int((3.0 - 0.9) / 0.05) + 1):
                    sc = 3.0 - k * 0.05
                    if best and sc <= best[0] + 1e-6:
                        break
                    hit = next(((tx, ty) for tx in [v * 0.5 for v in range(-12, 13)]
                                for ty in [v * 0.5 for v in range(-8, 13)]
                                if feasible(base, sc, tx, ty, rot, btn, text)), None)
                    if hit:
                        found = (sc, hit[0], hit[1])
                        break
                if found and (best is None or found[0] > best[0] + 1e-6):
                    best = (found[0], found[1], found[2], rot, btn, text)
                    print(f"  better: scale={found[0]:.3f} tx={found[1]} ty={found[2]} rot={rot} "
                          f"button={btn} text={text}", flush=True)
    return best


if __name__ == "__main__":
    b = search(sys.argv[1])
    print("BEST", b)
