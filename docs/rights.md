# What is public, what is not

Public: this database's own entries (lemmata, glosses, chāyā with stated basis, Tibetan
equivalents, grammar, alignments), plus short evidentiary sentences from the commentaries with
citation.

Not in the repository:
* The joint working edition of the Caryāgītikoṣa (unpublished, co-authored) and everything
  derived from it. The Caryāgīti stratum is therefore not part of `entries.tsv` for now; it will
  be re-sourced from published editions (Munidatta's commentary, Kværne 1977; Śāstrī 1916;
  Bagchi–Śāstrī 1956; Bhayani 1997), with sigla.
* Rows from other unpublished drafts held for provisional work.
* The verse text of the Paramātmaprakāśa (Upadhye's edition; rights still to be decided): its
  rows give the word, chāyā, gloss, dictionary and grammar, with the context withheld.
* Running commentary text (Sanskrit/Tibetan commentary, Mekhalāṭīkā): this is edition text.
* Scans or OCR of in-copyright works (Tagare, Sen, etc.).

`scripts/validate.py` checks these rules on every push.
