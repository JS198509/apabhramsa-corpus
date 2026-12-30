# Apabhraṃśa Corpus (PADA)

An open, word-level database of Apabhraṃśa from the dohā and tantra-gīti literature, Buddhist
and Jaina: every attested form, in its verse context, with Sanskrit *chāyā*, Tibetan equivalent,
English, dictionary entries, grammatical form, and an explicit record of **what each chāyā rests
on** (commentary, edition, conjecture).

Maintained by Julian Schott (University of Vienna). Built to be reused, corrected and extended —
for philology, for lexicography, and as aligned data for machine translation (e.g. DharmaMitra).

## The data: one table

[`data/entries.tsv`](data/entries.tsv): one row per attested occurrence, 5,014 rows under
2,952 lemmata.

| Column | Content |
|---|---|
| `lemma` | Apabhraṃśa headword. All spelling variants of the word stand in the same cell, `(var. …)`, followed by the attested forms; the rows of one lemma follow each other directly |
| `source` | author, work, locus — edition and basis — `[row id]` |
| `label` | tradition · genre: `Bauddha · Dohā`, `Bauddha · Tantra (vajragīti)`, `Jaina · Dohā` |
| `context` | the whole verse or pāda, the word marked `⟨ ⟩` |
| `chāyā (word ‖ verse)` | the word's Sanskrit equivalent ‖ the verse's chāyā, equivalent marked `⟨ ⟩` |
| `Tibetan / other languages (word ‖ verse)` | the word's equivalent ‖ the canonical translation of the verse |
| `English (word ‖ verse)` | gloss of the word ‖ translation of the verse |
| `dictionary entries` | Monier-Williams, Pāia-sadda-mahaṇṇavo, DharmaMitra senses (automatic, labelled) |
| `grammatical form` | curated note, or `(auto, per chāyā) …` |
| `discussion` | status (CURATED / AUTO), basis of the chāyā, notes, the commentary's gloss on the word, `[→ ADD]` flags |

| Stratum | Rows | Sources |
|---|---|---|
| Bauddha · Dohā | 2,459 | Kāṇha (Amitavajra, Mekhalāṭīkā), Tilopā (Sārārthapañjikā), Saraha (Mathes & Szántó 2024) |
| Bauddha · Tantra (vajragīti) | 588 | Hevajra, Kṛṣṇayamāri, Buddhakapāla (Abhayapaddhati), Sarvabuddhasamāyoga, Ḍākārṇava |
| Jaina · Dohā | 1,967 | Yogīndu's Paramātmaprakāśa with Brahmadeva's Vṛtti (ed. Upadhye), term rows; verse text withheld |

The Caryāgīti stratum is not yet included: it will be re-sourced from published editions, see
[docs/rights.md](docs/rights.md). `data/sources.tsv` lists the sources consulted, `data/legend.tsv`
the abbreviations. Full column definitions: [docs/schema.md](docs/schema.md).

## Read this before relying on a row

* The basis in `discussion` says where the chāyā comes from. `PRIMARY` = given by a commentary or
  editor. `CONJECTURE (Claude)` = built from the Tibetan and context, **not** a philological judgement.
* Lemma, variant grouping and automatic grammatical forms are derived by rule from the form and
  its chāyā. They are a first sorting, to be corrected.
* Dictionary entries marked `MW:`, `PSM:`, `DM:` or `(auto)` are context-free pointers, not meanings.
* `[→ ADD]` marks places still to be checked at the primary source.
* This is a working scholarly dataset, not an edition. Corrections are welcome.

## Using and extending it

```bash
python3 scripts/validate.py          # check the table and the rights policy
```

`scripts/build_entries.py` rebuilds the table from the project's working exports (see
[docs/updating.md](docs/updating.md)). Contributions: see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence and citation

* Data: CC BY 4.0 (`LICENSE-data`). Code: MIT (`LICENSE-code`).
* The licence covers this database's own entries only. The source editions keep their own rights.
* Cite via `CITATION.cff` (a Zenodo DOI will be added at the first release).
