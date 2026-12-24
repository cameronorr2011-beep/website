#!/usr/bin/env python3
"""Build the PBR-1 parts list CSV and the on-page BOM section from one JSON source.

Usage: python3 tools/algaephyte-pbr/build_bom.py
Writes:
  assets/algaephyte-pbr/algaephyte-pbr-1-bom.csv
  algaephyte/pbr/index.html  (only the block between BOM:START and BOM:END)
"""
import csv
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "algaephyte/pbr/data/bom-pbr1-v1.json"
CSV_OUT = ROOT / "assets/algaephyte-pbr/algaephyte-pbr-1-bom.csv"
PAGE = ROOT / "algaephyte/pbr/index.html"


def load():
    data = json.loads(SRC.read_text(encoding="utf-8"))
    total = 0
    for group in data["groups"]:
        group["subtotal"] = sum(i["qty"] * i["usd"] for i in group["items"])
        group["count"] = len(group["items"])
        total += group["subtotal"]
    data["total"] = total
    return data


def write_csv(data):
    CSV_OUT.parent.mkdir(parents=True, exist_ok=True)
    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Category", "Item", "Specification", "Qty", "Indicative USD each",
                    "Indicative USD extended", "Role in PBR-1", "Design / correction note"])
        for group in data["groups"]:
            for i in group["items"]:
                w.writerow([group["name"], i["item"], i["spec"], i["qty"], i["usd"],
                            i["qty"] * i["usd"], i["role"], i["note"]])
        w.writerow(["TOTAL", "Indicative single-unit research prototype estimate", "", "", "", data["total"], "", data["price_basis"]])
    print(f"CSV: {CSV_OUT.relative_to(ROOT)} ({len(data['groups'])} groups, {sum(g['count'] for g in data['groups'])} line items, est. ${data['total']:,})")


def table_html(data):
    out = []
    out.append('<div class="pbr-bom-total"><p class="pbr-eyebrow">Guide price for one unit</p>'
               f'<p class="pbr-bom-figure">≈ US${data["total"]:,}</p>'
               '<p class="pbr-small">Rounded 2026 estimate for one research prototype, ±30%. Not a quote. '
               'Leaves out assembly work, calibration services, lab tests, shared lab instruments, tax and shipping.</p></div>')
    for gi, group in enumerate(data["groups"]):
        rows = []
        for i in group["items"]:
            rows.append(
                f'<tr><th scope="row">{html.escape(i["item"])}</th>'
                f'<td>{html.escape(i["spec"])}</td>'
                f'<td class="num">{i["qty"]}</td>'
                f'<td>{html.escape(i["role"])}</td>'
                f'<td>{html.escape(i["note"])}</td>'
                f'<td class="num">${i["usd"] * i["qty"]:,}</td></tr>')
        out.append(
            f'<details class="pbr-bom-group"{" open" if gi == 0 else ""}><summary><span class="pbr-bom-name">{html.escape(group["name"])}</span>'
            f'<span class="pbr-bom-meta">{group["count"]} items · est. ${group["subtotal"]:,}</span></summary>'
            '<div class="pbr-table-wrap"><table class="pbr-table pbr-bom-table"><thead><tr>'
            '<th scope="col">Part</th><th scope="col">What it is</th><th scope="col">Qty</th>'
            '<th scope="col">What it does</th><th scope="col">Design note / correction</th><th scope="col">Est. USD</th>'
            '</tr></thead><tbody>' + "".join(rows) + '</tbody></table></div></details>')
    return "\n".join(out)


def inject(block):
    text = PAGE.read_text(encoding="utf-8")
    pattern = re.compile(r"(<!-- BOM:START -->).*?(<!-- BOM:END -->)", re.S)
    if not pattern.search(text):
        raise SystemExit("BOM markers not found in page; write the page first.")
    text = pattern.sub(lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), text)
    PAGE.write_text(text, encoding="utf-8")
    print("Injected BOM block into", PAGE.relative_to(ROOT))


if __name__ == "__main__":
    data = load()
    write_csv(data)
    if PAGE.exists():
        inject(table_html(data))
    (ROOT / "algaephyte/pbr/data/bom-summary.json").write_text(
        json.dumps({"total_estimate_usd": data["total"], "groups": [
            {"id": g["id"], "name": g["name"], "items": g["count"], "subtotal_usd": g["subtotal"]} for g in data["groups"]],
            "price_basis": data["price_basis"]}, indent=2) + "\n", encoding="utf-8")
