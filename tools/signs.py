"""Zodiac configurations for the star hair clip.

Each sign lists its LED stars in board order (D1, D2, ...): name, RA and Dec
in degrees (J2000), visual magnitude, and the charlieplex pair (anode line,
cathode line). With 4 lines there are 12 possible pairs, so up to 12 stars.

The constellation is drawn as seen in the sky (north up, east left), scaled by
`scale` mm per degree and shifted by (tx, ty) mm from the board centre.
"""
import math

SIGNS = {
    "sagittarius": dict(
        title="Sagittarius", dates="Nov 22 - Dec 21",
        front_text=("SAGITTARIUS", 0.0, 14.0, 0),          # text, x, y, angle
        button_angle=126,                                   # lower-left point
        size="0805",                                        # hand-solder build: 0805 parts throughout
        battery="myoung",                                   # ₹15 Evelta holder instead of the ₹57 Keystone
        button="shouhan",                                   # Evelta SHOUHAN button with a datasheet footprint
        scale=2.1, tx=-2.0, ty=1.5,                         # from tools/fit_layout.py (upright)
        stars=[  # name, RA, Dec, mag, (anode, cathode), colour
            ("Alnasl", 271.452, -30.424, 2.98, (0, 1), "warm"),
            ("Kaus Media", 275.249, -29.828, 2.70, (1, 0), "warm"),
            ("Kaus Australis", 276.043, -34.385, 1.85, (0, 2), "warm"),
            ("Kaus Borealis", 276.993, -25.421, 2.81, (1, 2), "warm"),
            ("Phi", 281.414, -26.991, 3.17, (2, 1), "warm"),
            ("Nunki", 283.816, -26.297, 2.05, (0, 3), "warm"),
            ("Tau", 286.735, -27.670, 3.32, (3, 0), "warm"),
            ("Ascella", 285.653, -29.880, 2.60, (2, 0), "warm"),
        ],
        lines=[("Alnasl", "Kaus Media"), ("Alnasl", "Kaus Australis"), ("Kaus Media", "Kaus Australis"),
               ("Kaus Media", "Kaus Borealis"), ("Kaus Borealis", "Phi"), ("Kaus Media", "Phi"),
               ("Kaus Australis", "Ascella"), ("Phi", "Ascella"), ("Phi", "Nunki"),
               ("Nunki", "Tau"), ("Tau", "Ascella")],
    ),
    "capricorn": dict(
        title="Capricorn", dates="Dec 22 - Jan 19",
        front_text=("CAPRICORN", -17.3, -5.0, 18),          # along the left point
        button_angle=126,
        size="0603",           # v2: 0603 warm white LEDs (Reichelt LED LL 0603 WW), 0805 passives
        shop="reichelt",       # v2: every part from Reichelt
        battery="keystone",
        button="omron",          # v2: Omron B3S-1000P (Reichelt)
        scale=1.6, tx=1.0, ty=3.5,                          # from tools/fit_layout.py
        # the sea-goat triangle. Nashira and Psi are left out: each sits right next to a brighter
        # star (Deneb Algedi, Omega) and two LEDs that close cannot both fit at hand-solder size
        stars=[
            ("Algedi", 304.514, -12.545, 3.57, (0, 1), "warm"),
            ("Dabih", 305.253, -14.781, 3.05, (1, 0), "warm"),
            ("Omega", 312.955, -26.919, 4.11, (2, 0), "warm"),
            ("24 Cap", 316.781, -25.006, 4.50, (1, 2), "warm"),
            ("Zeta", 321.667, -22.411, 3.74, (2, 1), "warm"),
            ("Deneb Algedi", 326.760, -16.127, 2.85, (0, 3), "warm"),
            ("Iota", 320.562, -16.835, 4.28, (3, 0), "warm"),
            ("Theta", 316.487, -17.233, 4.07, (1, 3), "warm"),
        ],
        lines=[("Algedi", "Dabih"), ("Dabih", "Omega"), ("Omega", "24 Cap"),
               ("24 Cap", "Zeta"), ("Zeta", "Deneb Algedi"), ("Deneb Algedi", "Iota"),
               ("Iota", "Theta"), ("Theta", "Dabih")],
    ),
    "scorpio": dict(
        title="Scorpio", dates="Oct 23 - Nov 21",
        front_text=("SCORPIO", -18.4, -5.4, 18),            # along the left point
        button_angle=54,                                    # lower-right point (the tail uses the left)
        scale=1.12, tx=-0.6, ty=1.2,
        nudge={"Acrab": (-0.3, 1.0)},                       # mm, keeps it clear of the board edge
        size="0603",           # v2: same 0603 warm white LED as Capricorn (Reichelt LED LL 0603 WW)
        button="omron",        # v2: same Omron B3S-1000P button as Capricorn (Reichelt)
        battery="keystone",    # v2: Keystone 3034 (Reichelt KZH 20SMD), same as Capricorn
        shop="reichelt",
        stars=[
            ("Acrab", 241.359, -19.806, 2.62, (0, 1), "warm"),
            ("Dschubba", 240.083, -22.622, 2.29, (1, 0), "warm"),
            ("Fang", 239.713, -26.114, 2.89, (0, 2), "warm"),
            ("Antares", 247.352, -26.432, 1.06, (2, 0), "warm"),     # v2: warm white like the rest (no orange part)
            ("Paikauhale", 248.971, -28.216, 2.82, (0, 3), "warm"),
            ("Larawag", 252.541, -34.293, 2.29, (3, 0), "warm"),
            ("Xamidimura", 252.968, -38.048, 3.00, (1, 2), "warm"),
            ("Zeta", 253.646, -42.361, 3.62, (2, 1), "warm"),
            ("Eta", 258.038, -43.239, 3.33, (1, 3), "warm"),
            ("Sargas", 264.330, -42.998, 1.86, (3, 1), "warm"),
            ("Iota", 266.896, -40.127, 2.99, (2, 3), "warm"),
            ("Shaula", 263.402, -37.104, 1.62, (3, 2), "warm"),
        ],
        lines=[("Acrab", "Dschubba"), ("Dschubba", "Fang"), ("Dschubba", "Antares"),
               ("Antares", "Paikauhale"), ("Paikauhale", "Larawag"), ("Larawag", "Xamidimura"),
               ("Xamidimura", "Zeta"), ("Zeta", "Eta"), ("Eta", "Sargas"), ("Sargas", "Iota"),
               ("Iota", "Shaula")],
    ),
}

LED_PARTS = {
    # v2 (Reichelt) boards: one warm white 0603 LED for every star
    "warm0603": ("LED LL 0603 WW", "LED LL 0603 WW (warm white 0603, 3000 K, 200 mcd)", "Reichelt (LED LL 0603 WW)", 0.10,
                 "https://www.reichelt.com/de/en/shop/search/LED%20LL%200603%20WW"),
    "warm0805": ("XL-2012WWC-DS", "Xinglight XL-2012WWC-DS (warm white 0805, 2800-3500K)", "Robu (R199160)", 2.12,
                 "https://robu.in/product/xl-2012wwc-ds-xinglight-2800k3500k-yellow-lens-positive-stick-white-120-0805-led-indication-discrete-rohs/"),
    # colour: (value prefix, manufacturer part, supplier, price, link)
    "warm": ("XL-1608WWC-06", "Xinglight XL-1608WWC-06 (warm white 0603)", "Robu (R199114)", 0.50,
             "https://robu.in/product/xl-1608wwc-06-xinglight-20ma-780mcd-yellow-lens-20%e2%84%8385%e2%84%83-positive-stick-white-130-70mw-3-3v-0603-led-indication-discrete-rohs/"),
    "orange": ("LED orange 0603", "Generic 0603 orange LED", "Robu (827881)", 0.65,
               "https://robu.in/?s=0603+Surface+Mount+LED+Orange&post_type=product"),
}


def project(stars, scale, tx, ty, rot=0.0):
    """sky -> board mm: north up, east left, then rotated `rot` degrees (screen, clockwise) and shifted"""
    ras = [s[1] for s in stars]
    des = [s[2] for s in stars]
    ra0, de0 = (min(ras) + max(ras)) / 2, (min(des) + max(des)) / 2
    k = math.cos(math.radians(de0))
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = {}
    for s in stars:
        x, y = -(s[1] - ra0) * k * scale, -(s[2] - de0) * scale
        out[s[0]] = (x * c - y * s_ + tx, x * s_ + y * c + ty)
    return out


def get(sign, **override):
    cfg = dict(SIGNS[sign])
    cfg.update(override)
    cfg["sign"] = sign
    cfg.setdefault("size", "0603")
    pairs = [s[4] for s in cfg["stars"]]
    assert len(set(pairs)) == len(pairs) <= 12, f"{sign}: charlieplex pairs must be unique"
    cfg["xy"] = project(cfg["stars"], cfg["scale"], cfg["tx"], cfg["ty"], cfg.get("rot", 0.0))
    for name, (dx, dy) in cfg.get("nudge", {}).items():
        x, y = cfg["xy"][name]
        cfg["xy"][name] = (x + dx, y + dy)
    # hand-solder builds turn LEDs 90 degrees where needed; the 0603 (JLC) layout is fixed as checked
    cfg["led_rot"] = (led_rotations(cfg["xy"], cfg["size"]) if not cfg.get("jlc")
                      else {n: 0 for n in cfg["xy"]})
    return cfg


def led_key(colour, size):
    """LED_PARTS key for a colour at a part size (falls back to the 0603 part)"""
    k = f"{colour}{size}"
    return k if k in LED_PARTS else colour


def led_value(star, size="0603"):
    name, colour = star[0], star[5]
    return f"{LED_PARTS[led_key(colour, size)][0]} ({name})"


def weight(star, all_stars):
    """firmware brightness weight 0..255: brighter real stars glow a little more;
    the orange LED runs at a lower forward voltage, so it is toned down to match"""
    mags = [s[3] for s in all_stars]
    lo, hi = min(mags), max(mags)
    w = 255 - (star[3] - lo) / ((hi - lo) or 1) * 60
    if star[5] == "orange":
        w *= 0.4
    return int(round(w))


# ---------------------------------------------------------------- buttons
# robu: generic 3x6x2.5 mm 2-pin from Robu, project footprint (hand assembly)
# jlc:  XKB TS-1187A-B-A-B 5.1x5.1 mm, exact KiCad footprint, JLC basic part C318884
BUTTONS = {
    "robu": ("@clip", "SW_SMD_3x6mm_2pin", "clip:SW_SMD_3x6mm_2pin", "3x6x2.5mm SMD tactile"),
    "jlc": ("Button_Switch_SMD", "SW_Push_1P1T_XKB_TS-1187A", "Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A",
            "TS-1187A-B-A-B"),
    # shouhan: SHOUHAN TS342A2P-WZ 3.9x2.9 mm top-push 2-pin from Evelta, footprint drawn from its datasheet
    "shouhan": ("@clip", "SW_SHOUHAN_TS342A2P", "clip:SW_SHOUHAN_TS342A2P", "TS342A2P-WZ"),
    # omron: Omron B3S-1000P 6x6 mm SMD, exact KiCad footprint, sold by Reichelt (OMR B3S-1000P)
    "omron": ("Button_Switch_SMD", "SW_SPST_B3S-1000", "Button_Switch_SMD:SW_SPST_B3S-1000", "B3S-1000P"),
}


# where the button sits: (distance from the board centre in mm, extra rotation in degrees).
# The 6x6 mm Omron is turned so its 10 mm pad span runs along the star point, and sits further in.
BUTTON_PLACE = {"omron": (16.4, 90)}


def button_place(cfg):
    return BUTTON_PLACE.get(cfg.get("button"), (18.6, 0))


def button(cfg):
    return BUTTONS[cfg.get("button") or ("jlc" if cfg.get("jlc") else "robu")]


# ---------------------------------------------------------------- JLCPCB parts (checked 16 Nov 2026)
LCSC = {
    "U1": "C1337190",                  # ATTINY412-SSNR
    "warm": "C965810",                 # XL-1608WWC-06 warm white 0603
    "orange": "C965800",               # XL-1608UOC-06 orange 0603
    "R47": "C17714",                   # 47R 0805 (basic)
    "R470": "C17710",                  # 470R 0805 (basic)
    "C1": "C49678",                    # 100nF 0805 X7R (basic)
    "SW1": "C318884",                  # TS-1187A-B-A-B (basic)
    "SW1_shouhan": "C557591",          # SHOUHAN TS342A2P-WZ
    "warm0805": "C3646928",            # XL-2012WWC-DS warm white 0805
    "BT1": "C964827",                  # MYOUNG MY-2032-10 (LCSC has no Keystone 3034; that was JLC-only C5199422)
}


# ---------------------------------------------------------------- hand-solder (1206) variants
# Footprint half-sizes (mm) of each LED's copper + silkscreen, used for layout checks and for
# trimming the constellation lines.  Index by the sign's "size" key.
LED_HALF = {"0603": (1.95, 1.2), "0805": (2.2, 1.35), "1206": (2.75, 1.45)}


def led_rotations(xy, size, clearance=0.35):
    """Turn an LED 90 degrees when that is the only way to keep it off its neighbours."""
    hx, hy = LED_HALF[size]
    names = list(xy)
    rot = {n: 0 for n in names}

    def box(n, r):
        x, y = xy[n]
        a, b = (hx, hy) if r == 0 else (hy, hx)
        return x - a, y - b, x + a, y + b

    def hit(b1, b2):
        return not (b1[2] + clearance <= b2[0] or b2[2] + clearance <= b1[0] or
                    b1[3] + clearance <= b2[1] or b2[3] + clearance <= b1[1])

    for _ in range(3):
        for n in names:
            def clashes(r):
                return sum(hit(box(n, r), box(m, rot[m])) for m in names if m != n)
            if clashes(rot[n]) and clashes(90 - rot[n]) < clashes(rot[n]):
                rot[n] = 90 - rot[n]
    return rot


def footprints(size):
    """lib:footprint for R, C and LED at a part size (shared by the board and schematic generators)"""
    if size == "1206":
        return {"R": "Resistor_SMD:R_1206_3216Metric_Pad1.30x1.75mm_HandSolder",
                "C": "Capacitor_SMD:C_1206_3216Metric_Pad1.33x1.80mm_HandSolder",
                "D": "LED_SMD:LED_1206_3216Metric_Pad1.42x1.75mm_HandSolder"}
    return {"R": "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder",
            "C": "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder",
            "D": "LED_SMD:LED_0805_2012Metric_Pad1.15x1.40mm_HandSolder" if size == "0805"
            else "LED_SMD:LED_0603_1608Metric_Pad1.05x0.95mm_HandSolder"}


# ---------------------------------------------------------------- coin-cell holders
# (board lib, footprint, schematic lib:footprint, value, BOM: mpn, supplier, price, link, note)
BATTERIES = {
    "keystone": ("Battery", "BatteryHolder_Keystone_3034_1x20mm", "Battery:BatteryHolder_Keystone_3034_1x20mm",
                 "CR2032", "Keystone 3034", "Lion Circuits", 56.53, "https://www.lioncircuits.com/parts/3034",
                 "Solder last on the back"),
    "myoung": ("@clip", "BatteryHolder_MYOUNG_MY-2032-10_CR2032", "clip:BatteryHolder_MYOUNG_MY-2032-10_CR2032",
               "CR2032", "MYOUNG MY-2032-10 (CR2032-H SMT)", "Evelta (333-MY-2032-10)", 14.75,
               "https://evelta.com/cr2032-battery-holder-cr-2032-h-smt/",
               "Strap-style, 3.75 mm high. Solder last on the back; slide the cell in + side up, centred on the printed circle"),
}


def battery(cfg):
    return BATTERIES[cfg.get("battery", "keystone")]


# ---------------------------------------------------------------- Reichelt (v2 boards, checked 23 Nov 2026)
# (Reichelt product #, description, price EUR incl. 19% VAT for small quantities, link)
REICHELT = {
    "U1": ("ATTINY412-SSN", "Microchip ATtiny412-SSN, SOIC-8", 0.75,
           "https://www.reichelt.com/de/en/shop/product/8-bit_attiny_avr-risc_microcontroller_4_kb_20_mhz_soic-8-335529"),
    "LED": ("LED LL 0603 WW", "LED 0603 warm white 3000 K, 200 mcd", 0.10,
            "https://www.reichelt.com/de/en/shop/search/LED%20LL%200603%20WW"),
    "R47": ("SMD-0805 47,0", "Resistor 0805 47 ohm", 0.015, "https://www.reichelt.com/de/en/shop/search/SMD-0805%2047%2C0"),
    "R470": ("SMD-0805 470", "Resistor 0805 470 ohm", 0.015, "https://www.reichelt.com/de/en/shop/search/SMD-0805%20470"),
    "C1": ("X7R-G0805 100N", "Capacitor 0805 100 nF X7R", 0.035, "https://www.reichelt.com/de/en/shop/search/X7R-G0805%20100N"),
    "SW1": ("OMR B3S-1000P", "Omron B3S-1000P tactile button, SMD 6x6 mm", 0.49,
            "https://www.reichelt.com/de/en/shop/product/push-button_smd_1_no_contact_no_-243060"),
    "BT1": ("KZH 20SMD", "Keystone 3034 CR2032 clip, SMD", 0.65,
            "https://www.reichelt.com/de/en/shop/product/button_cell_clip_smd-56574"),
}
