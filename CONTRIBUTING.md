# Contributing

1. Open an issue or pull request. One logical change per PR.
2. Edit `data/entries.tsv`. Keep the ten columns and their order; do not change row ids
   (the `[…]` at the end of `source`); new rows get new ids.
3. Keep the rows of one lemma together; a new spelling variant goes into the lemma cell as
   `(var. …)`.
4. Every chāyā needs a basis in `discussion`: commentary, edition with page/verse, or `CONJECTURE`.
5. Run `python3 scripts/validate.py` before submitting; CI runs it too.
6. Do not paste text from in-copyright editions beyond a short cited sentence.
