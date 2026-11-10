#!/usr/bin/env python3
"""Export the public Apabhramsa data from the working workbook (v8) to data/*.tsv and *.jsonl.

Usage:  python3 scripts/export_public.py path/to/apabhramsa_term_database_v8.xlsx

Rights policy (see docs/rights.md):
  * Caryagiti: every column that rests on the unpublished Draft CGK (Old Bengali word,
    pada context, chaya, apparatus, English translation of the draft) is WITHHELD.
    Rows keep ID, locus, Munidatta lemma/gloss, Tibetan (Toh. 2293), English gloss,
    grammar, dictionary pointers. Re-sourcing from published editions is a later pass.
  * Long running commentary text (Sanskrit/Tibetan commentary, Mekhalatika) is withheld
    everywhere: it is the text of the editions, not of this database.
"""
import csv, json, sys, re
import openpyxl

SRC = sys.argv[1]
OUT = "data"

# Verse-level text of these works is NOT exported (edition rights still to be decided,
# see docs/rights.md). Their term rows (word, chaya, gloss) are exported as usual.
# Yogindu / Joindu = Paramatmaprakasa (Jaina_Doha stratum, Upadhye's edition).
RESTRICTED_VERSE_AUTHORS = ("Yogīndu", "Joindu", "Yogindu")
RESTRICTED_VERSE_COLUMNS = ("apa", "chaya", "full_verse_ms_G", "tibetan", "tibetan_ref")

# sheet -> (output file, [(workbook header, public column name)])
SPEC = {
 "Standalone_Doha": ("standalone_doha_terms.tsv", [
   ("ID","id"),("Author","author"),("Work (commentary)","work"),("Locus","locus"),
   ("Apabhraṃśa term","apa_term"),("Context (verse)","context_verse"),
   ("Sanskrit chāyā","chaya"),("Chāyā basis","chaya_basis"),
   ("Commentary gloss (sentence containing the equivalent)","commentary_gloss"),
   ("Tibetan (matched in verse)","tibetan"),("English gloss","english_gloss"),
   ("Grammatical note","grammar"),("Meaning range — MW on chāyā (auto)","mw_auto"),
   ("PSM hits (auto)","psm_auto"),("Testimonia / cross-refs","testimonia"),
   ("Status / notes","status")]),
 "Doha_Verses": ("doha_verses.tsv", [
   ("ID","id"),("Author","author"),("Work (commentary)","work"),("Locus","locus"),
   ("Apabhraṃśa","apa"),("Sanskrit chāyā / commentary gloss","chaya"),
   ("Chāyā basis","chaya_basis"),("Tibetan","tibetan"),("Tib. ref","tibetan_ref"),
   ("Full verse in ms. G (Saraha)","full_verse_ms_G"),("Testimonia","testimonia"),
   ("Edition","edition")]),
 "Tantra_Verses": ("tantra_verses.tsv", [
   ("ID","id"),("Work","work"),("Locus","locus"),("Context","context"),
   ("Apabhraṃśa","apa"),("Variants","variants"),("Sanskrit chāyā","chaya"),
   ("Chāyā basis","chaya_basis"),("Commentary (summary)","commentary_summary"),
   ("Tibetan (Derge)","tibetan"),("Tib. ref","tibetan_ref"),("Tib. mode","tibetan_mode"),
   ("English","english"),("English basis","english_basis"),("Notes","notes")]),
 "Tantra_Terms": ("tantra_terms.tsv", [
   ("ID","id"),("Verse","verse_id"),("Work","work"),("Locus","locus"),
   ("Apa term","apa_term"),("Context","context"),("Sanskrit chāyā (aligned)","chaya"),
   ("Chāyā basis","chaya_basis"),("Tibetan (matched in verse)","tibetan"),
   ("English gloss (auto)","english_gloss"),("Meaning range — MW (auto)","mw_auto"),
   ("PSM hits (auto)","psm_auto"),("Notes","notes")]),
 # Caryagiti: Draft-CGK-dependent columns deliberately NOT listed
 "Caryagiti": ("caryagiti_terms.tsv", [
   ("ID","id"),("Song","song"),("Author · Rāga","author_raga"),("Pāda","pada"),
   ("Munidatta (lemma + gloss)","munidatta_lemma_gloss"),
   ("Tibetan (Tōh. 2293 root verse)","tibetan"),("English gloss","english_gloss"),
   ("Grammatical note","grammar"),("Meaning range — MW on chāyā (auto)","mw_auto"),
   ("PSM (Pāia-sadda-mahaṇṇavo) hits (auto)","psm_auto"),("Status / notes","status")]),
 "Caryagiti_Padas": ("caryagiti_padas.tsv", [
   ("ID","id"),("Song","song"),("Author","author"),("Rāga","raga"),("Pāda","pada"),
   ("Tibetan (Tōh. 2293 root verse)","tibetan")]),
 "Sources": ("sources.tsv", [("Category","category"),("Text","text"),
   ("Location / Link","location"),("Status","status")]),
 "Legend": ("legend.tsv", [("Abbrev.","abbrev"),("Full Reference","reference"),
   ("Notes / Link","notes")]),
}
# Saraha verses come from Mathes & Szanto 2024 (Wisdom): the full ms. G verse column is kept,
# commentary text is dropped (never exported at all, see SPEC).

def clean(v):
    if v is None: return ""
    s = str(v).replace("\xa0", " ").strip()
    return re.sub(r"\s*\n\s*", " ¶ ", s)

def sheet_rows(wb, name):
    it = wb[name].iter_rows(values_only=True)
    header = [clean(h) for h in next(it)]
    for r in it:
        if any(clean(c) for c in r):
            yield dict(zip(header, (clean(c) for c in r)))

def main():
    wb = openpyxl.load_workbook(SRC, read_only=True)
    skipped = [n for n in wb.sheetnames if n not in SPEC and n not in ("README","Caryagiti_JunePilot")]
    for n in skipped:
        print(f"WARNING: sheet '{n}' is not in SPEC and was NOT exported (add it deliberately)")
    import os, datetime
    m = re.search(r"_v(\d+)", os.path.basename(SRC))
    json.dump({"workbook": os.path.basename(SRC), "version": int(m.group(1)) if m else None,
               "exported_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")},
              open(f"{OUT}/SOURCE.json", "w"), indent=1)
    tables = {}
    for sheet, (fname, cols) in SPEC.items():
        rows = []
        for r in sheet_rows(wb, sheet):
            rows.append({new: r.get(old, "") for old, new in cols})
        # drop the legend's section-divider rows
        if sheet == "Legend":
            rows = [r for r in rows if r["reference"] or r["notes"]]
        # the workbook reuses a few IDs (two rows with the same ID but different terms):
        # keep the first as is, give later ones a ~2, ~3 ... suffix so IDs are unique keys
        if rows and "id" in rows[0]:
            seen = {}
            for r in rows:
                seen[r["id"]] = seen.get(r["id"], 0) + 1
                if seen[r["id"]] > 1:
                    r["id"] = f'{r["id"]}~{seen[r["id"]]}'
        if sheet == "Doha_Verses":
            for r in rows:
                if any(a in r["author"] for a in RESTRICTED_VERSE_AUTHORS):
                    for c in RESTRICTED_VERSE_COLUMNS:
                        r[c] = ""
                    r["edition"] = "verse text withheld (edition rights pending); see term rows"
        tables[sheet] = rows
        with open(f"{OUT}/{fname}", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=[n for _, n in cols], delimiter="\t",
                               quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
            w.writeheader(); w.writerows(rows)
        print(f"{fname}: {len(rows)} rows")

    # parallel corpus: one record per verse, published strata only
    with open(f"{OUT}/parallel.jsonl", "w", encoding="utf-8") as f:
        n = 0
        for r in tables["Doha_Verses"]:
            if not r["apa"]:
                continue   # withheld verse text
            f.write(json.dumps({"id": r["id"], "stratum": "Doha", "source": r["work"],
              "locus": r["locus"], "apa": r["apa"], "sanskrit": r["chaya"],
              "tibetan": r["tibetan"], "basis": r["chaya_basis"]}, ensure_ascii=False)+"\n"); n += 1
        for r in tables["Tantra_Verses"]:
            f.write(json.dumps({"id": r["id"], "stratum": "Tantra", "source": r["work"],
              "locus": r["locus"], "apa": r["apa"], "sanskrit": r["chaya"],
              "tibetan": r["tibetan"], "english": r["english"], "basis": r["chaya_basis"]},
              ensure_ascii=False)+"\n"); n += 1
        print(f"parallel.jsonl: {n} records")

    # glossary: term-level, published strata only
    with open(f"{OUT}/glossary.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["term","chaya","tibetan","gloss","basis","stratum","locus"])
        n = 0
        for sh, strat in (("Standalone_Doha","Doha"),("Tantra_Terms","Tantra")):
            for r in tables[sh]:
                w.writerow([r["apa_term"], r["chaya"], r["tibetan"], r["english_gloss"],
                            r["chaya_basis"], strat, r["locus"]]); n += 1
        print(f"glossary.tsv: {n} rows")

if __name__ == "__main__":
    main()
