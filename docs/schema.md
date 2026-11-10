# Schema

All TSV files: UTF-8, tab-separated, header row, one record per line. Line breaks inside a cell are
written ` ¶ `. Empty = no data. IDs are stable keys; if the working workbook reused an ID, later
rows carry a `~2`, `~3` suffix.

## Term tables (`standalone_doha_terms`, `tantra_terms`, `caryagiti_terms`)
`id` · `author`/`work`/`locus` (where the form occurs) · `apa_term` (the attested form) ·
`context_verse` · `chaya` (Sanskrit equivalent) · **`chaya_basis`** (what the chāyā rests on) ·
`commentary_gloss` (sentence of the commentary containing the equivalent) · `tibetan` ·
`english_gloss` · `grammar` · `mw_auto` (Monier-Williams senses of the chāyā) · `psm_auto`
(Pāia-sadda-mahaṇṇavo homographs for the Apa. form) · `testimonia` · `status`.

`chaya_basis` values: `PRIMARY…` (commentary/editor), `PARTIAL PRIMARY`, `CONJECTURE (Claude)`,
`NO MATCH … [→ ADD]` (to be checked), `Munidatta pratīka` (Old Bengali lost; word known only from
the commentary's lemma).

## Verse tables (`doha_verses`, `tantra_verses`, `caryagiti_padas`)
Verse/pāda-level records with Apabhraṃśa, chāyā, Tibetan and edition/source references.

## `parallel.jsonl`
`{id, stratum, source, locus, apa, sanskrit, tibetan, [english], basis}`

## `glossary.tsv`
`term, chaya, tibetan, gloss, basis, stratum, locus`
