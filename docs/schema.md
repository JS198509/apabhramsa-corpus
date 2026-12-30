# Schema of `data/entries.tsv`

UTF-8, tab-separated, header row, one attested occurrence per line. Empty cell = no data.
Rows are sorted by lemma; all rows of one lemma are contiguous.

| # | Column | Rule |
|---|---|---|
| 1 | `lemma` | Apabhraṃśa headword. Nouns and adjectives as stem (`citta`, `sahāva`), verbs as root with hyphen (`jāṇ-`, `bhaṇ-`), pronouns as `ta-/sa- (tad)`, `ja- (yad)`, `haũ (asmad)` etc. Spelling variants of the same word follow in the same cell as `(var. …)`, then `— forms: …` lists every attested form. Variants are recognised across b/v, ṇ/n, single/double consonants and ya-/va-śruti; vowel length and retroflex/dental are kept apart; nominal homographs are separated by their chāyā (bhava ≠ bhaya). |
| 2 | `source` | `author, work, locus — edition / basis  [row id]`. The row id is stable. Ids repeat only where one form occurs twice in one verse. |
| 3 | `label` | `tradition · genre`: `Bauddha · Dohā`, `Bauddha · Tantra (vajragīti)`, `Jaina · Dohā` (further traditions, e.g. Kabīr, as they are added). |
| 4 | `context` | the whole verse or pāda; the word is marked `⟨ ⟩`. Withheld text is replaced by a note. |
| 5 | `chāyā (word ‖ verse)` | Sanskrit equivalent of the word ` ‖ ` chāyā of the whole verse, the equivalent marked `⟨ ⟩` where it is found. |
| 6 | `Tibetan / other languages (word ‖ verse)` | equivalent of the word (only when found in the verse's own translation) ` ‖ ` the translation of the verse; `(transliterated …)` / `(absent)` where the canonical text has no translation. |
| 7 | `English (word ‖ verse)` | gloss of the word ` ‖ ` translation of the verse. |
| 8 | `dictionary entries` | `MW:` Monier-Williams senses of the chāyā, `PSM:` Pāia-sadda-mahaṇṇavo hits, `DM:` DharmaMitra translation of the chāyā word; `MW (auto)` and `MW <headword> <page,col>` in the Jaina rows. All automatic. |
| 9 | `grammatical form` | curated note, else `(auto, per chāyā) …` = read off the Sanskrit chāyā, not the Apabhraṃśa ending. |
| 10 | `discussion` | `status:` CURATED / AUTO · `basis:` what the chāyā rests on · notes · `comm.:` the sentence of the commentary that glosses the word · `[→ ADD]` flags. |

## Basis values
`PRIMARY …` (commentary or editor gives it) · `PARTIAL PRIMARY` · `CONJECTURE (Claude)` (from the
Tibetan and context, not a philological judgement) · `Vṛtti chāyā, auto <score>` (Brahmadeva,
automatically aligned) · `NO MATCH … [→ ADD]` (to be checked).

## Separators
` ‖ ` separates the word level from the verse level inside one cell; ` · ` separates the parts of
`discussion`; `⟨ ⟩` marks the word in a verse.
