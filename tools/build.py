"""Build everything for one zodiac sign (or all of them).

  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/build.py scorpio
  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/build.py all

Writes hardware/<sign>/ (schematic, board, fab outputs, BOM) and
firmware/<sign>_twinkle/, and stops with an error if ERC, DRC or the
schematic/board parity check finds anything.
"""
import csv, json, os, re, shutil, subprocess, sys, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import signs

PY = sys.executable
KCLI = os.path.join(os.path.dirname(PY), "kicad-cli.exe")
LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"


def run(*args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode not in (0, 5):          # kicad-cli exits 5 when a report has violations
        sys.exit(f"failed: {' '.join(args)}\n{r.stdout}\n{r.stderr}")
    return r.stdout + r.stderr


def bom_reichelt(cfg, path):
    """v2 boards: every part from Reichelt (prices in EUR incl. VAT)"""
    n = len(cfg["stars"])
    rows = [["Designator", "Qty per board", "Description", "Reichelt #", "Price each (EUR)", "Link", "Notes"]]
    for des, qty, key, note in [
        ("U1", 1, "U1", ""),
        (",".join(f"D{k + 1}" for k in range(n)), n, "LED", "Cathode = pad nearest the silkscreen bracket"),
        ("R1,R2,R3,R4", 4, "R47", ""),
        ("R5", 1, "R470", "On the back next to the programming pads"),
        ("C1", 1, "C1", ""),
        ("SW1", 1, "SW1", ""),
        ("BT1", 1, "BT1", "Solder last, on the back; + side of the cell faces up"),
    ]:
        rn, desc, price, link = signs.REICHELT[key]
        rows.append([des, qty, desc, rn, f"{price:.3f}", link, note])
    rows.append(["—", 1, "Coin cell CR2032 3 V", "any brand", "—", "", "Not soldered"])
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def bom(cfg, path):
    if cfg.get("shop") == "reichelt":
        return bom_reichelt(cfg, path)
    stars = cfg["stars"]
    rows = [["Designator", "Qty per board", "Qty to buy", "Description", "Value", "Manufacturer part",
             "Supplier", "Price each (INR)", "Line total (INR)", "Link", "Notes"]]

    def add(des, n, buy, desc, val, mpn, sup, price, link, note=""):
        total = f"{price * buy:.2f}" if isinstance(price, (int, float)) else "—"
        rows.append([des, n, buy, desc, val, mpn, sup, f"{price:.2f}" if isinstance(price, (int, float)) else price,
                     total, link, note])

    add("U1", 1, 2, "Microcontroller AVR 8-pin (UPDI)", "ATtiny412-SS", "Microchip ATTINY412-SSN", "Robu (R194840)",
        147.0, "https://robu.in/product/attiny412-ssn-microchip-8-bit-mcu-avr-family-attiny412-series-microcontrollers-avr-20-mhz-4-kb-8-pins-soic/",
        "Buy a spare")
    by_colour = {}
    for k, s in enumerate(stars):
        by_colour.setdefault(s[5], []).append(f"D{k + 1}")
    for colour, refs in by_colour.items():
        val, mpn, sup, price, link = signs.LED_PARTS[signs.led_key(colour, cfg.get("size", "0603"))]
        names = ", ".join(s[0] for s in stars if s[5] == colour)
        add(",".join(refs), len(refs), len(refs) + (7 if colour == "warm" else 4), f"LED {cfg.get('size', '0603')} ({colour})", val, mpn,
            sup, price, link, f"Stars: {names}. Cathode = pad nearest the silkscreen bracket")
    add("R1,R2,R3,R4", 4, 10, "Resistor 5% 0805", "47 ohm", "Yageo RC0805JR-0747RL", "Robu (R189290)", 0.18,
        "https://robu.in/product/rc0805jr-0747rl-yageo-smd-chip-resistor-47-ohm-%c2%b1-5-125-mw-0805-2012-metric-thick-film-general-purpose/")
    add("R5", 1, 5, "Resistor 1% 0805 (SerialUPDI programming resistor)", "470 ohm", "Yageo RC0805FR-07470RL",
        "Robu (R135914)", 0.33,
        "https://robu.in/product/rc0805fr-07470rl-yageo-res-thick-film-0805-470-ohm-1-0-125w1-8w-%c2%b1100ppm-c-pad-smd-t-r/",
        "On the back next to the programming pads")
    add("C1", 1, 5, "Capacitor X7R 0805", "100 nF", "Generic 100nF 0805", "Robu (595344)", 0.79,
        "https://robu.in/product/100nf-0805-surface-mount-multilayer-ceramic-capacitor-pack-of-40/",
        "Check the pack size on the page")
    if cfg.get("button") == "shouhan":
        add("SW1", 1, 5, "Tactile push button SMD 2-pin, top push, 3.9x2.9x2 mm", "TS342A2P-WZ",
            "SHOUHAN TS342A2P-WZ", "Evelta (336-TS342A2P-WZ)", 7.28,
            "https://evelta.com/tactile-switch-2-pin-spst-smd-round-button-4x2-9mm-ts342a2p-wz/",
            "250 gf press; footprint from the maker's datasheet")
    elif cfg.get("jlc"):
        add("SW1", 1, 1, "Tactile push button SMD 4-pin 5.1x5.1 mm", "TS-1187A-B-A-B", "XKB TS-1187A-B-A-B",
            "JLCPCB / LCSC (C318884)", "—", "https://jlcpcb.com/partdetail/XKBConnection-TS_1187A_B_AB/C318884",
            "Fitted by JLC assembly")
    else:
        add("SW1", 1, 5, "Tactile push button SMD 2-pin", "3x6x2.5 mm", "Generic", "Robu (524297)", 2.5,
            "https://robu.in/product/362-5mm-tactile-push-button-switch-20pcs/",
            "Check leg spacing ~7.8 mm before ordering boards")
    b = signs.battery(cfg)
    add("BT1", 1, 1, "CR2032 coin cell holder SMD", "CR2032", b[4], b[5], b[6], b[7], b[8])
    add("—", 1, 1, "Coin cell 3 V", "CR2032", "Duracell CR2032 (pack of 5)", "Robu (R100155)", 109.0,
        "https://robu.in/product/duracell-cr2032-3v-lithium-coin-battery-pack-of-5/", "Pack of 5")
    add("—", 1, 1, "Hair clip blank", "35-45 mm", "Generic", "Amazon.in", "—",
        "https://www.amazon.in/s?k=Hair+Clip+Blanks", "Glue in the marked band on the back with E6000 or epoxy")
    add("—", 1, 1, "USB-serial adapter for programming (one-time tool)", "CH340G", "CH340G USB to TTL converter",
        "Robu (24628)", 65.0, "https://robu.in/product/usb-rs232-pl2303-ttl-converter-adapter-aurdino-nano-raspberry-pi/",
        "Set to 3.3 V; wire VCC/GND/RX/TX to the same-named pads")
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(rows)


def lcsc_for(ref, value, cfg):
    if ref == "U1": return signs.LCSC["U1"]
    if ref.startswith("D"):
        star = cfg["stars"][int(ref[1:]) - 1]
        return signs.LCSC[signs.led_key(star[5], cfg.get("size", "0603"))]
    if ref == "SW1" and cfg.get("button") == "shouhan":
        return signs.LCSC["SW1_shouhan"]
    if ref == "R5": return signs.LCSC["R470"]
    if ref.startswith("R"): return signs.LCSC["R47"]
    if ref in ("C1", "SW1", "BT1"): return signs.LCSC[ref]
    return None


def jlc(cfg, pcb, fab):
    """JLCPCB assembly files: BOM (Comment, Designator, Footprint, LCSC Part #) and
    CPL (Designator, Mid X, Mid Y, Layer, Rotation). Test pads are not parts and are left out."""
    sign = cfg["sign"]
    pos = os.path.join(fab, "pos.csv")
    run(KCLI, "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "-o", pos, pcb)
    with open(pos, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    os.remove(pos)
    cpl, groups = [], {}
    for r in rows:
        ref = r["Ref"]
        if ref.startswith("TP"):
            continue
        lc = lcsc_for(ref, r["Val"], cfg)
        assert lc, f"no LCSC part for {ref}"
        cpl.append([ref, f"{float(r['PosX']):.4f}mm", f"{float(r['PosY']):.4f}mm",
                    "Top" if r["Side"].lower() == "top" else "Bottom", f"{float(r['Rot']):.1f}"])
        key = (r["Val"].split(" (")[0], r["Package"], lc)
        groups.setdefault(key, []).append(ref)
    natural = lambda s: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]
    with open(os.path.join(fab, f"{sign}-clip-JLC-BOM.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (val, pkg, lc), refs in sorted(groups.items(), key=lambda kv: natural(sorted(kv[1], key=natural)[0])):
            w.writerow([val, ",".join(sorted(refs, key=natural)), pkg, lc])
    with open(os.path.join(fab, f"{sign}-clip-JLC-CPL.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        w.writerows(sorted(cpl, key=lambda r: natural(r[0])))


def firmware(cfg):
    stars = cfg["stars"]
    n = len(stars)
    # The Reichelt "LED LL 0603 WW" sits on the board the other way round to the footprint's
    # pin 1 = cathode (found on Capricorn v2: the two unpaired LEDs stayed dark), so on 0603
    # boards the firmware drives each LED with anode and cathode swapped.
    flip = cfg.get("size") == "0603"
    table, weights = [], []
    for k, s in enumerate(stars):
        w = signs.weight(s, stars)
        weights.append(w)
        a, c = (s[4][1], s[4][0]) if flip else s[4]
        table.append(f"  {{{a}, {c}, {w:3d}}},  // D{k + 1} {s[0]:<14s} mag {s[3]:.2f}"
                     + (" (orange LED)" if s[5] == "orange" else ""))
    heart = weights.index(max(weights))                    # brightest star beats in Heartbeat mode
    t = open(os.path.join(HERE, "twinkle_template.ino"), encoding="utf-8").read()
    t = (t.replace("{{TITLE}}", cfg["title"]).replace("{{N}}", str(n))
          .replace("{{HEART}}", str(heart)).replace("{{HEART_NAME}}", stars[heart][0])
          .replace("{{TABLE}}", "\n".join(table)))
    d = os.path.join(ROOT, "firmware", f"{cfg['sign']}_twinkle")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, f"{cfg['sign']}_twinkle.ino"), "w", encoding="utf-8").write(t)


def build(sign):
    cfg = signs.get(sign)
    proj = os.path.join(ROOT, "hardware", sign)
    fab = os.path.join(proj, "fab")
    pcb = os.path.join(proj, f"{sign}-clip.kicad_pcb")
    sch = os.path.join(proj, f"{sign}-clip.kicad_sch")
    print(f"== {sign}")
    print(run(PY, os.path.join(HERE, "generate_schematic.py"), sign).strip())
    print(run(PY, "-u", os.path.join(HERE, "generate_board.py"), sign).strip().splitlines()[-2])

    erc = os.path.join(proj, "erc.rpt"); drc = os.path.join(proj, "drc.rpt")
    run(KCLI, "sch", "erc", "--severity-all", "-o", erc, sch)
    run(KCLI, "pcb", "drc", "--schematic-parity", "--severity-all", "-o", drc, pcb)
    e, d = open(erc).read(), open(drc).read()
    os.remove(erc); os.remove(drc)
    erc_line = re.search(r"ERC messages: (\d+)", e)
    counts = [int(x) for x in re.findall(r"Found (\d+)", d)]
    print("   ERC messages:", erc_line.group(1), "| DRC violations/unconnected/footprint:", counts,
          "| parity issues:", re.search(r"(\d+) schematic parity", d).group(1) if "schematic parity" in d else 0)
    if int(erc_line.group(1)) or any(counts) or re.search(r"[1-9]\d* schematic parity", d):
        print(e); print(d); sys.exit(f"{sign}: checks failed")

    if os.path.isdir(fab):
        shutil.rmtree(fab)
    gdir = os.path.join(fab, "gerbers")
    os.makedirs(gdir)
    run(KCLI, "sch", "export", "pdf", "-o", os.path.join(fab, f"{sign}-clip-schematic.pdf"), sch)
    run(KCLI, "pcb", "export", "gerbers", "--layers", LAYERS, "-o", gdir + os.sep, pcb)
    run(KCLI, "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th", "-o", gdir + os.sep, pcb)
    with zipfile.ZipFile(os.path.join(fab, f"{sign}-clip-gerbers.zip"), "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(gdir)):
            z.write(os.path.join(gdir, f), f)
    for side in ("top", "bottom"):
        run(KCLI, "pcb", "render", "--side", side, "--width", "1200", "--height", "1200", "--background",
            "transparent", "-o", os.path.join(fab, f"preview-{'front' if side == 'top' else 'back'}.png"), pcb)
    bom(cfg, os.path.join(fab, f"{sign}-clip-BOM.csv"))
    if cfg.get("jlc"):
        jlc(cfg, pcb, fab)
    firmware(cfg)
    print("   outputs written")


if __name__ == "__main__":
    for s in (signs.SIGNS if sys.argv[1] == "all" else [sys.argv[1]]):
        build(s)
