"""Combined shopping list for one Sagittarius + one Capricorn clip, plus per-store upload files.

  "C:/Program Files/KiCad/10.0/bin/python.exe" tools/combined_bom.py

Writes (in the project root):
  combined-BOM-sagittarius-capricorn.csv   everything, grouped by store, with links and totals
  order-evelta-quick-order.csv              upload at evelta.com/quick-order  (columns: sku, qty)
  order-robu.csv                            for robu.in/bom-tool               (SKU, product, MPN, qty)
Run tools/build.py first so the per-sign BOMs are current.
"""
import csv, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SIGNS = ["sagittarius", "capricorn"]
BUY = {  # quantities to buy for both clips, including spares of the tiny parts
    "Microchip ATTINY412-SSN": 3, "Yageo RC0805JR-0747RL": 15, "Yageo RC0805FR-07470RL": 5,
    "Generic 100nF 0805": 5, "MYOUNG MY-2032-10 (CR2032-H SMT)": 3, "SHOUHAN TS342A2P-WZ": 5,
    "Duracell CR2032 (pack of 5)": 1, "CH340G USB to TTL converter": 1,
}


def main():
    rows, order = {}, []
    for s in SIGNS:
        with open(os.path.join(ROOT, "hardware", s, "fab", f"{s}-clip-BOM.csv"), encoding="utf-8") as f:
            for r in csv.DictReader(f):
                key = (r["Manufacturer part"], r["Description"])
                if key not in rows:
                    rows[key] = dict(r, per={})
                    order.append(key)
                rows[key]["per"][s] = int(r["Qty per board"])
    items = []
    for k in order:
        r = rows[k]; d = r["Description"]; note = r["Notes"]
        sa, ca = r["per"].get("sagittarius", 0), r["per"].get("capricorn", 0)
        if "one-time" in d:
            sa = ca = "shared"; tot, buy = 1, 1
        elif "Coin cell" in d:
            tot, buy = "2 cells", 1; note = "Pack of 5 covers both clips plus spares"
        elif "Hair clip" in d:
            tot, buy = "2 clips", "1 pack"; note = "Buy a pack; one per clip. " + note
        else:
            tot = sa + ca
            buy = 25 if "LED" in d else BUY.get(k[0], tot)
        if "LED" in d:
            note = "16 on the boards + spares (0805 parts are easy to lose). Cathode = pad nearest the silkscreen bracket"
        if "holder" in d:
            note = "2 on the boards + 1 spare. " + note
        store = r["Supplier"].split(" (")[0]
        sku = (re.search(r"\(([^)]+)\)", r["Supplier"]) or [None, ""])[1]
        try:
            line = float(r["Price each (INR)"]) * buy
        except (ValueError, TypeError):
            line = None
        items.append(dict(store=store, sku=sku, desc=d, value=r["Value"], mpn=k[0], sa=sa, ca=ca, tot=tot,
                          buy=buy, supplier=r["Supplier"], price=r["Price each (INR)"], line=line,
                          link=r["Link"], note=note))
    rank = {"Robu": 0, "Evelta": 1, "Amazon.in": 2}
    items.sort(key=lambda it: rank.get(it["store"], 9))

    out = [["Order from", "Item", "Description", "Value", "Manufacturer part", "On Sagittarius", "On Capricorn",
            "Total needed", "Qty to buy", "Supplier / SKU", "Price each (INR)", "Line total (INR)", "Link", "Notes"]]
    sub = {}
    for i, it in enumerate(items, 1):
        if it["line"] is not None:
            sub[it["store"]] = sub.get(it["store"], 0) + it["line"]
        out.append([it["store"], i, it["desc"], it["value"], it["mpn"], it["sa"], it["ca"], it["tot"], it["buy"],
                    it["supplier"], it["price"], f"{it['line']:.2f}" if it["line"] is not None else "—",
                    it["link"], it["note"]])
    ship = {"Robu": "free above ₹999, check the site", "Evelta": "₹45 + GST under ₹1000"}
    for st, v in sub.items():
        out.append([st, "", "", "", "", "", "", "", "", "SUBTOTAL", f"{v:.2f}", "", f"Shipping: {ship.get(st, '-')}"])
    out.append(["", "", "", "", "", "", "", "", "", "TOTAL", f"{sum(sub.values()):.2f}", "",
                "1 Sagittarius + 1 Capricorn, with spares. Excludes PCBs, hair clips and shipping."])
    with open(os.path.join(ROOT, "combined-BOM-sagittarius-capricorn.csv"), "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows(out)

    with open(os.path.join(ROOT, "order-evelta-quick-order.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sku", "qty"])
        for it in items:
            if it["store"] == "Evelta":
                w.writerow([it["sku"], it["buy"]])
    # Robu BOM tool template (robu.in/robu_bom_tool.xlsx): exactly three columns SKU, MPN, Qty
    clean_mpn = {"Microchip ATTINY412-SSN": "ATTINY412-SSN", "Yageo RC0805JR-0747RL": "RC0805JR-0747RL",
                 "Yageo RC0805FR-07470RL": "RC0805FR-07470RL", "Generic 100nF 0805": "100nF 0805",
                 "Duracell CR2032 (pack of 5)": "CR2032", "CH340G USB to TTL converter": "CH340G"}
    with open(os.path.join(ROOT, "order-robu.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["SKU", "MPN", "Qty"])
        for it in items:
            if it["store"] == "Robu":
                mpn = clean_mpn.get(it["mpn"]) or it["mpn"].split(" (")[0].replace("Xinglight ", "")
                w.writerow([it["sku"], mpn, it["buy"]])
    for st, v in sub.items():
        print(f"{st}: ₹{v:.2f}")
    print(f"total ₹{sum(sub.values()):.2f}")


if __name__ == "__main__":
    main()
