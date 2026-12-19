"""LCSC orders for hand assembly: one file per board, with generous spares.

  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/lcsc_bom.py [N]     (default N = 5 boards of each)

Writes order-lcsc-capricorn-<N>x.csv and order-lcsc-scorpio-<N>x.csv in the project root, for
lcsc.com's BOM tool (Upload BOM -> map the columns: LCSC Part Number, Quantity).
Part numbers checked on lcsc.com / jlcpcb.com parts on 22 Nov 2026. LCSC raises a line to its
minimum order quantity when that is higher than the quantity here.

CR2032 cells and the CH340G programming adapter are not on LCSC: buy those locally.
"""
import csv, math, os, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

# spare policy (redundancy): extra = max(floor, ceil(need * fraction))
#   chip / button / holder: a few whole spares     LEDs: 30%      passives: 50%, at least 10
BOARDS = {
    "capricorn": [  # (LCSC #, manufacturer part, manufacturer, description, per board, spare fraction, spare floor)
        ("C1337190", "ATTINY412-SSNR", "Microchip", "8-bit AVR MCU, SOIC-8", 1, 0.20, 3),
        ("C3646928", "XL-2012WWC-DS", "XINGLIGHT", "LED warm white 2800-3500K, 0805", 8, 0.30, 6),
        ("C17714", "0805W8F470JT5E", "UNI-ROYAL", "Resistor 47 ohm 1% 0805", 4, 0.50, 10),
        ("C17710", "0805W8F4700T5E", "UNI-ROYAL", "Resistor 470 ohm 1% 0805 (programming)", 1, 0.50, 10),
        ("C49678", "CC0805KRX7R9BB104", "YAGEO", "Capacitor 100nF 50V X7R 0805", 1, 0.50, 10),
        ("C557591", "TS342A2P-WZ", "SHOU HAN", "Tactile switch 2-pin, 3.9x2.9x2 mm", 1, 0.50, 3),
        ("C964827", "MY-2032-10", "MYOUNG", "CR2032 holder, strap style, SMT", 1, 0.50, 3),
    ],
    "scorpio": [
        ("C1337190", "ATTINY412-SSNR", "Microchip", "8-bit AVR MCU, SOIC-8", 1, 0.20, 3),
        ("C965810", "XL-1608WWC-06", "XINGLIGHT", "LED warm white, 0603 (11 per board)", 11, 0.30, 6),
        ("C965800", "XL-1608UOC-06", "XINGLIGHT", "LED orange, 0603 (Antares, 1 per board)", 1, 0.50, 3),
        ("C17714", "0805W8F470JT5E", "UNI-ROYAL", "Resistor 47 ohm 1% 0805", 4, 0.50, 10),
        ("C17710", "0805W8F4700T5E", "UNI-ROYAL", "Resistor 470 ohm 1% 0805 (programming)", 1, 0.50, 10),
        ("C49678", "CC0805KRX7R9BB104", "YAGEO", "Capacitor 100nF 50V X7R 0805", 1, 0.50, 10),
        ("C318884", "TS-1187A-B-A-B", "XKB Connection", "Tactile switch 5.1x5.1x1.5 mm", 1, 0.50, 3),
        ("C964827", "MY-2032-10", "MYOUNG", "CR2032 holder, strap style, SMT", 1, 0.50, 3),
    ],
}


def combined(n):
    """one file for ordering both boards together: same LCSC # merged, spares worked out on the total"""
    merged = {}
    for board, lines in BOARDS.items():
        for lc, mpn, mfr, desc, per, frac, floor in lines:
            m = merged.setdefault(lc, dict(mpn=mpn, mfr=mfr, descs=[], need=0, frac=frac, floor=floor, boards=[]))
            m["need"] += per * n
            m["boards"].append(board.capitalize())
            m["descs"].append(desc)
    out = os.path.join(ROOT, f"order-lcsc-combined-{n}x.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["LCSC Part Number", "Manufacture Part Number", "Manufacturer", "Quantity", "Description",
                    f"Needed for {n} Capricorn + {n} Scorpio", "Spares", "Used on"])
        for lc, m in merged.items():
            spare = max(m["floor"], math.ceil(m["need"] * m["frac"]))
            w.writerow([lc, m["mpn"], m["mfr"], m["need"] + spare, m["descs"][0].split(" (")[0], m["need"], spare,
                        " + ".join(m["boards"])])
    print(f"== combined x{n}: {len(merged)} lines -> {out}")


def main(n):
    combined(n)
    for board, lines in BOARDS.items():
        out = os.path.join(ROOT, f"order-lcsc-{board}-{n}x.csv")
        print(f"== {board} x{n}")
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["LCSC Part Number", "Manufacture Part Number", "Manufacturer", "Quantity", "Description",
                        f"Needed for {n} boards", "Spares"])
            for lc, mpn, mfr, desc, per, frac, floor in lines:
                need = per * n
                spare = max(floor, math.ceil(need * frac))
                w.writerow([lc, mpn, mfr, need + spare, desc, need, spare])
                print(f"  {lc:10s} {mpn:20s} need {need:3d} + spare {spare:3d} = {need + spare}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
