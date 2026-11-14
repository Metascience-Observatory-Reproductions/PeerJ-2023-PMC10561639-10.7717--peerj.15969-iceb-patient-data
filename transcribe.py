"""Transcribe the published values of PMC10561639 into CSV files.

Needs the two third-party files in sources/ (not committed; see README):
  sources/peerj-11-15969-s001.xlsx        Supplemental Information 1, "Raw data" (sheet "Sheet1")
  sources/10.7717--peerj.15969.xml        the article's JATS XML from Europe PMC

Writes:
  peerj_15969_s001_raw_data.csv   every row of Sheet1 below the two header rows, the paper's column names
  table1_baseline.csv             Table 1, as printed
  table2_events.csv               Table 2, as printed
Run:  python transcribe.py     (needs openpyxl; the committed CSVs are the output)
"""
import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
SRC = HERE / "sources"


def raw_data():
    ws = openpyxl.load_workbook(SRC / "peerj-11-15969-s001.xlsx").active
    rows = list(ws.iter_rows(values_only=True))
    header = ["excel_row", "ID"] + list(rows[0][1:11])
    out = []
    for i, r in enumerate(rows[2:], start=3):          # rows 1 and 2 are the header and a legend row
        cells = []
        for v in r[:11]:
            cells.append(v if isinstance(v, str) else (str(int(v)) if float(v).is_integer() and not isinstance(v, float) else repr(v)))
        out.append([i] + cells)
    with open(HERE / "peerj_15969_s001_raw_data.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(out)
    return len(out)


def text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()


def tables():
    root = ET.parse(SRC / "10.7717--peerj.15969.xml").getroot()
    for tw in root.iter("table-wrap"):
        label = text(tw.find("label"))
        name = {"Table 1": "table1_baseline.csv", "Table 2": "table2_events.csv"}.get(label)
        if not name:
            continue
        rows = []
        for tr in tw.iter("tr"):
            cells = [text(c) for c in tr if c.tag in ("td", "th")]
            if any(cells):
                rows.append(cells)
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(rows)
        print(label, "->", name, f"({len(rows)} rows)")


if __name__ == "__main__":
    print("raw data rows:", raw_data())
    tables()
