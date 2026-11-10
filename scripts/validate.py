#!/usr/bin/env python3
"""Validate data/: headers, unique IDs, no withheld columns, no Draft-CGK leakage."""
import csv, json, sys, glob, os, re
ok = True
def fail(msg):
    global ok; ok = False; print("FAIL:", msg)

FORBIDDEN_HEADERS = {"commentary_sanskrit","commentary_tibetan","mekhalatika","context_pada",
                     "variants_draft","chaya_draft","english_draft","old_bengali","ob_term"}
ID_FILES = ["standalone_doha_terms","doha_verses","tantra_verses","tantra_terms",
            "caryagiti_terms","caryagiti_padas"]
for name in ID_FILES:
    p = f"data/{name}.tsv"
    if not os.path.exists(p): fail(f"missing {p}"); continue
    with open(p, encoding="utf-8", newline="") as f:
        r = csv.DictReader(f, delimiter="\t"); rows = list(r)
    bad = FORBIDDEN_HEADERS & set(r.fieldnames)
    if bad: fail(f"{p}: withheld columns present: {bad}")
    ids = [x["id"] for x in rows]
    if any(not i for i in ids): fail(f"{p}: empty id")
    dup = {i for i in ids if ids.count(i) > 1}
    if dup: fail(f"{p}: duplicate ids, e.g. {sorted(dup)[:3]}")
    print(f"ok  {p}: {len(rows)} rows")

# Draft-CGK leakage: the markers the workbook uses for withheld text
for p in glob.glob("data/*.tsv") + glob.glob("data/*.jsonl"):
    t = open(p, encoding="utf-8").read()
    if p.endswith("caryagiti_terms.tsv") or p.endswith("caryagiti_padas.tsv"):
        if re.search(r"Draft CGK chāyā|Variants \(Draft", t): fail(f"{p}: Draft CGK marker present")
for line in open("data/parallel.jsonl", encoding="utf-8"):
    json.loads(line)
print("ok  data/parallel.jsonl parses")
sys.exit(0 if ok else 1)
