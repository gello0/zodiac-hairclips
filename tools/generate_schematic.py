"""Generate hardware/<sign>/<sign>-clip.kicad_sch to match the board.

Every pin gets a short wire stub ending in a net label or power symbol, so the
sheet reads like a netlist. Symbol UUIDs are derived from the reference
designator, and generate_board.py uses the same UUIDs, so KiCad links each
footprint to its symbol (Update PCB from Schematic / DRC parity work).

  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/generate_schematic.py sagittarius
"""
import math, os, re, sys, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import signs

CFG = signs.get(sys.argv[1])
SIGN = CFG["sign"]
PROJ_DIR = os.path.join(HERE, "..", "hardware", SIGN)
OUT = os.path.join(PROJ_DIR, f"{SIGN}-clip.kicad_sch")
SYMLIB = "C:/Program Files/KiCad/10.0/share/kicad/symbols/"
PROJECT = f"{SIGN}-clip"
NS = uuid.UUID("6a1f5b2e-8d3c-4c7a-9b10-5a6e2f7d9c01")


def uid(*parts):
    return str(uuid.uuid5(NS, "/".join(str(p) for p in parts)))


def sym_uuid(ref):
    """shared with generate_board.py"""
    return uid("symbol", ref)


ROOT = uid("root-sheet")

# ------------------------------------------------------------ library symbols
_cache = {}


def top_children(blk):
    """the direct child s-expressions of a '(symbol ...)' block"""
    kids, d, start, i = [], 0, None, 0
    in_str = False
    while i < len(blk):
        ch = blk[i]
        if in_str:
            if ch == "\\":
                i += 1
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch == "(":
            d += 1
            if d == 2:
                start = i
        elif ch == ")":
            if d == 2:
                kids.append(blk[start:i + 1])
            d -= 1
        i += 1
    return kids


def lib_block(lib, name):
    key = (lib, name)
    if key in _cache:
        return _cache[key]
    t = open(SYMLIB + lib + ".kicad_sym", encoding="utf-8").read()

    def block(n):
        i = t.index(f'(symbol "{n}"')
        d = 0
        for j in range(i, len(t)):
            if t[j] == "(":
                d += 1
            elif t[j] == ")":
                d -= 1
                if d == 0:
                    return t[i:j + 1]

    blk = block(name)
    m = re.search(r'\(extends "([^"]+)"\)', blk)
    if m:                                   # derived symbol: embed the flattened parent under this name
        parent = m.group(1)
        child_props = [c for c in top_children(blk) if c.startswith("(property")]
        pblk = block(parent)
        kids = top_children(pblk)
        head = pblk[:pblk.index(kids[0])]
        keep = [c for c in kids if not c.startswith("(property")]
        # parent's non-property header items (pin_names, exclude_from_sim, ...) first, then the child's fields
        first_unit = next(i for i, c in enumerate(keep) if c.startswith("(symbol"))
        body = keep[:first_unit] + child_props + keep[first_unit:]
        blk = head.replace(f'(symbol "{parent}"', f'(symbol "{name}"', 1) + "\n".join(body) + ")"
        blk = blk.replace(f'(symbol "{parent}_', f'(symbol "{name}_')
    pins = {}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\).*?\(number "([^"]*)"', blk, re.S):
        x, y, a, num = float(m.group(1)), float(m.group(2)), float(m.group(3)), m.group(4)
        pins[num] = (x, y, a)
    emb = blk.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)
    _cache[key] = (emb, pins)
    return _cache[key]


# ------------------------------------------------------------ design
FP = {
    "U1": "Package_SO:SOIC-8_3.9x4.9mm_P1.27mm",
    **signs.footprints(CFG["size"]),
    "SW": signs.button(CFG)[2],
    "BT": signs.battery(CFG)[2],
    "TP": "TestPoint:TestPoint_Pad_D1.5mm",
}
STARS = CFG["stars"]


def G(n):
    return round(n * 2.54, 2)


# ref, lib, symbol, x, y, value, footprint, {pin: net}  (net "GND"/"VCC" = power symbol)
PARTS = [
    ("U1", "MCU_Microchip_ATtiny", "ATtiny412-SS", G(36), G(30), "ATtiny412-SS", FP["U1"],
     {"1": "VCC", "2": "P0", "3": "P1", "4": "P2", "5": "P3", "6": "UPDI", "7": "BTN", "8": "GND"}),
    ("C1", "Device", "C", G(56), G(30), "100nF", FP["C"], {"1": "VCC", "2": "GND"}),
    ("BT1", "Device", "Battery_Cell", G(12), G(30), "CR2032", FP["BT"], {"1": "VCC", "2": "GND"}),
    ("SW1", "Switch", "SW_Push", G(14), G(50), signs.button(CFG)[3], FP["SW"], {"1": "BTN", "2": "GND"}),
    # programming pads, wired 1:1 to a USB-serial adapter: VCC, GND, RX, TX
    ("TP1", "Connector", "TestPoint", G(84), G(26), "VCC", FP["TP"], {"1": "VCC"}),
    ("TP3", "Connector", "TestPoint", G(90), G(26), "GND", FP["TP"], {"1": "GND"}),
    ("TP2", "Connector", "TestPoint", G(96), G(26), "RX", FP["TP"], {"1": "UPDI"}),
    ("TP4", "Connector", "TestPoint", G(102), G(26), "TX", FP["TP"], {"1": "UTX"}),
    # SerialUPDI: adapter TX reaches the UPDI pin through 470R, adapter RX listens directly
    ("R5", "Device", "R", G(108), G(32), "470R", FP["R"], {"1": "UPDI", "2": "UTX"}),
]
for k in range(4):
    PARTS.append((f"R{k + 1}", "Device", "R", G(66 + 7 * k), G(32), "47R", FP["R"], {"1": f"P{k}", "2": f"L{k}"}))
for k, star in enumerate(STARS):
    a, c = star[4]
    PARTS.append((f"D{k + 1}", "Device", "LED", G(42 + 15 * (k % 4)), G(50 + 8 * (k // 4)), signs.led_value(star, CFG["size"]),
                  FP["D"], {"1": f"L{c}", "2": f"L{a}"}))

# ------------------------------------------------------------ emit
out = []
pwr_n = [0]


def eff(hide=False, justify=None):
    j = f" (justify {justify})" if justify else ""
    h = " (hide yes)" if hide else ""
    return f"(effects (font (size 1.27 1.27)){j}{h})"


def symbol_inst(lib_id, ref, x, y, value, footprint, pins, ref_xy, val_xy, uuid_, hide_ref=False, in_bom=True):
    pin_lines = "\n".join(f'    (pin "{p}" (uuid "{uid(uuid_, "pin", p)}"))' for p in pins)
    return f'''  (symbol (lib_id "{lib_id}") (at {x} {y} 0) (unit 1)
    (exclude_from_sim no) (in_bom {"yes" if in_bom else "no"}) (on_board yes) (dnp no)
    (uuid "{uuid_}")
    (property "Reference" "{ref}" (at {ref_xy[0]} {ref_xy[1]} 0) {eff(hide_ref, "left")})
    (property "Value" "{value}" (at {val_xy[0]} {val_xy[1]} 0) {eff(False, "left")})
    (property "Footprint" "{footprint}" (at {x} {y} 0) {eff(True)})
    (property "Datasheet" "~" (at {x} {y} 0) {eff(True)})
    (property "Description" "" (at {x} {y} 0) {eff(True)})
{pin_lines}
    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1))))
  )'''


def wire(a, b):
    out.append(f'  (wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) '
               f'(uuid "{uid("wire", a, b)}"))')


def power(kind, at, rot=0):
    pwr_n[0] += 1
    ref = f"#PWR{pwr_n[0]:02d}" if kind != "PWR_FLAG" else f"#FLG{pwr_n[0]:02d}"
    u = uid("power", ref)
    emb, pins = lib_block("power", kind)
    out.append(f'''  (symbol (lib_id "power:{kind}") (at {at[0]} {at[1]} {rot}) (unit 1)
    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{u}")
    (property "Reference" "{ref}" (at {at[0]} {at[1]} 0) {eff(True)})
    (property "Value" "{kind}" (at {at[0]} {at[1] + (3.81 if kind == "GND" else -3.81)} 0) {eff(kind == "PWR_FLAG")})
    (property "Footprint" "" (at {at[0]} {at[1]} 0) {eff(True)})
    (property "Datasheet" "" (at {at[0]} {at[1]} 0) {eff(True)})
    (property "Description" "" (at {at[0]} {at[1]} 0) {eff(True)})
    (pin "1" (uuid "{uid(u, "pin")}"))
    (instances (project "{PROJECT}" (path "/{ROOT}" (reference "{ref}") (unit 1))))
  )''')


def label(name, at, outward):
    ang = {0: 0, 90: 90, 180: 180, 270: 270}[outward]
    just = {0: "left bottom", 180: "right bottom", 90: "left bottom", 270: "right bottom"}[outward]
    out.append(f'  (label "{name}" (at {at[0]} {at[1]} {ang}) (fields_autoplaced yes) '
               f'{eff(False, just)} (uuid "{uid("label", name, at)}"))')


used_libs = {}
flags_done = set()
for ref, lib, name, x, y, value, footprint, nets in PARTS:
    emb, pins = lib_block(lib, name)
    used_libs[f"{lib}:{name}"] = emb
    u = sym_uuid(ref)
    if lib.startswith("MCU_"):
        ref_xy, val_xy = (x + 2.54, y - 17.78), (x + 2.54, y + 17.78)
    elif name == "SW_Push":
        ref_xy, val_xy = (x - 2.54, y - 5.08), (x - 10.16, y - 7.62)
    elif name == "LED":                                  # horizontal parts: text above / below
        ref_xy, val_xy = (x - 2.54, y - 3.81), (x - 8.89, y + 3.81)
    else:
        ref_xy, val_xy = (x + 2.54, y - 1.27), (x + 2.54, y + 1.27)
    out.append(symbol_inst(f"{lib}:{name}", ref, x, y, value, footprint, list(pins), ref_xy, val_xy, u,
                           in_bom=not ref.startswith("TP")))
    for num, (px, py, pa) in pins.items():
        net = nets.get(num)
        if net is None:
            continue
        cx, cy = round(x + px, 2), round(y - py, 2)
        outward = int((pa + 180) % 360)
        dx, dy = round(math.cos(math.radians(outward)), 3), round(-math.sin(math.radians(outward)), 3)
        stub = 5.08 if net in ("GND", "VCC") else 2.54
        end = (round(cx + dx * stub, 2), round(cy + dy * stub, 2))
        wire((cx, cy), end)
        if net in ("GND", "VCC"):
            if net == "GND" and outward == 90:            # pin pointing up: route the stub sideways first
                side = (round(end[0] + 2.54, 2), end[1]); wire(end, side)
                down = (side[0], round(side[1] + 5.08, 2)); wire(side, down); end = down
            power(net, end, 180 if (net == "VCC" and outward == 270) else 0)
            if ref == "BT1" and net not in flags_done:    # the battery drives these nets
                flags_done.add(net)
                fl = (round(end[0] - 5.08, 2), end[1]); wire(end, fl); power("PWR_FLAG", fl)
        else:
            label(net, end, outward)
used_libs["power:GND"] = lib_block("power", "GND")[0]
used_libs["power:VCC"] = lib_block("power", "VCC")[0]
used_libs["power:PWR_FLAG"] = lib_block("power", "PWR_FLAG")[0]


def note(text, at, size=1.27):
    out.append(f'  (text "{text}" (exclude_from_sim no) (at {at[0]} {at[1]} 0) '
               f'(effects (font (size {size} {size})) (justify left top)) (uuid "{uid("text", text)}"))')


note(f"{CFG['title']} star hair clip", (G(6), G(6)), 2.5)
note("Charlieplexed LEDs: 4 MCU lines (L0..L3, each through 47R) drive 8 LEDs, one at a time.\\n"
     f"LED pin 2 = anode, pin 1 = cathode. Firmware: firmware/{SIGN}_twinkle.", (G(6), G(9)))
note("Button on PA3 (internal pull-up).\\nHold = adjust brightness, tap = sleep / wake.", (G(6), G(54)))
note("Programming pads on the back (2.54 mm pitch): VCC / GND / RX / TX.\\nWire each to the same-named pin of a 3.3 V USB-serial adapter (SerialUPDI).\\n"
     "R5 is the SerialUPDI resistor. Remove the coin cell first.", (G(78), G(15)))
note(f"The {len(STARS)} stars of {CFG['title']} (charlieplexed)", (G(36), G(45)), 1.8)

lib_syms = "\n".join("    " + v.replace("\n", "\n    ") for v in used_libs.values())
doc = f'''(kicad_sch
  (version 20250114)
  (generator "eeschema")
  (generator_version "9.0")
  (uuid "{ROOT}")
  (paper "A4")
  (title_block
    (title "{CFG['title']} star hair clip")
    (rev "1")
    (comment 1 "ATtiny412 + {len(STARS)} charlieplexed LEDs + CR2032")
  )
  (lib_symbols
{lib_syms}
  )
{chr(10).join(out)}
  (sheet_instances (path "/" (page "1")))
  (embedded_fonts no)
)
'''
open(OUT, "w", encoding="utf-8").write(doc)
print("wrote", OUT, len(PARTS), "parts")
