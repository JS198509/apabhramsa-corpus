# Updating the data

`data/entries.tsv` is built by `scripts/build_entries.py` from the working exports of the
Apabhraṃśa pipeline (kept with the project in Drive, not in this repository):

* `apa_glossary.tsv` and `apa_parallel_corpus.jsonl` (term and verse exports of the pipeline),
* for the Jaina stratum, the term and verse tabs of the Paramātmaprakāśa working sheet, as JSON
  arrays, until that stratum is merged into the pipeline.

```bash
python3 scripts/build_entries.py --glossary apa_glossary.tsv --corpus apa_parallel_corpus.jsonl \
    --jaina-terms terms.json --jaina-verses verses.json --rights repo --no-xlsx --out data/entries
python3 scripts/validate.py
git add -A && git commit -m "Update entries" && git push
```

`--rights repo` applies [rights.md](rights.md): it leaves out the Caryāgīti rows, rows from
unpublished sources, and the Paramātmaprakāśa verse text. Lemmata and variant groups are always
computed after that filter, so withheld forms never appear in a lemma cell. `data/SOURCE.json`
records which exports the table was built from.
