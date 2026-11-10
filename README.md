# Apabhraṃśa Corpus

An open, word-level database of Apabhraṃśa and Old Bengali terms from the dohā, tantra-gīti and
caryāgīti literature: each attested form with its verse context, Sanskrit *chāyā*, Tibetan
equivalent, gloss, grammatical note, dictionary pointers (MW, PSM) and an explicit record of
**what each chāyā rests on** (commentary, edition, conjecture).

Maintained by Julian Schott (University of Vienna). Built to be reused, corrected and extended —
for philology, for lexicography, and as aligned parallel data for machine translation
(e.g. DharmaMitra).

## What is in `data/`

| File | Content | Rows |
|---|---|---|
| `standalone_doha_terms.tsv` | Term rows: Kāṇha, Tilopa, Saraha dohās | ~2,460 |
| `doha_verses.tsv` | Verse-level table for the same dohās | 185 |
| `tantra_verses.tsv`, `tantra_terms.tsv` | Apabhraṃśa stanzas in Hevajra, Kṛṣṇayamāri, Buddhakapāla, Sarvabuddhasamāyoga, Ḍākārṇava (verses and terms) | 46 / 588 |
| `caryagiti_terms.tsv`, `caryagiti_padas.tsv` | Caryāgīti: Munidatta's glosses, Tibetan (Tōh. 2293), English glosses, grammar. **The Old Bengali word, chāyā and context columns are withheld for now**, see [docs/rights.md](docs/rights.md) | 2,387 / 257 |
| `parallel.jsonl` | One record per verse: Apabhraṃśa, Sanskrit, Tibetan, (English), basis | 231 |
| `glossary.tsv` | Flat term → chāyā → Tibetan → gloss list | ~3,050 |
| `sources.tsv`, `legend.tsv` | Sources consulted and abbreviations | |

Column definitions: [docs/schema.md](docs/schema.md).

## Read this before relying on a row

* `chaya_basis` says where the chāyā comes from. `PRIMARY` = given by a commentary or editor.
  `CONJECTURE (Claude)` = built from the Tibetan and context, **not** a philological judgement.
* `mw_auto` and `psm_auto` are automatic dictionary pointers, context-free, not meanings.
* `[→ ADD]` marks places still to be checked at the primary source.
* This is a working scholarly dataset, not an edition. Corrections are welcome.

## Using and extending it

```bash
python3 scripts/validate.py          # check the data files
```

Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md). Add or correct rows in the TSV files; keep
IDs stable; give a source for every chāyā.

## Licence and citation

* Data: CC BY 4.0 (`LICENSE-data`). Code: MIT (`LICENSE-code`).
* The licence covers this database's own entries only. The source editions keep their own rights.
* Cite via `CITATION.cff` (a Zenodo DOI will be added at the first release).
