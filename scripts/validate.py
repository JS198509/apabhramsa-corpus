#!/usr/bin/env python3
"""Validate data/entries.tsv: header, row shape, lemma grouping, and the rights policy
(docs/rights.md): no Caryāgīti rows from the unpublished Draft CGK, no provisional rows from
unpublished sources, no Paramātmaprakāśa verse text."""
import csv, re, sys

COLS = ['lemma', 'source', 'label', 'context', 'chāyā (word ‖ verse)',
        'Tibetan / other languages (word ‖ verse)', 'English (word ‖ verse)',
        'dictionary entries', 'grammatical form', 'discussion']
ok = True
def fail(msg):
    global ok; ok = False; print('FAIL:', msg)

with open('data/entries.tsv', encoding='utf-8', newline='') as f:
    rows = list(csv.reader(f, delimiter='\t'))
head, rows = rows[0], rows[1:]
if head != COLS: fail(f'header differs from the schema: {head}')
for i, r in enumerate(rows, 2):
    if len(r) != len(COLS): fail(f'line {i}: {len(r)} cells'); continue
    if not r[0] or not r[1] or not r[2]: fail(f'line {i}: lemma, source and label are required')
    if not re.search(r'\[[^\]]+\]\s*$', r[1]): fail(f'line {i}: source lacks a row id [..]')

# rows of one lemma must follow each other directly
seen, prev = set(), None
for r in rows:
    if r[0] != prev:
        if r[0] in seen: fail(f'lemma rows not contiguous: {r[0][:60]}')
        seen.add(r[0]); prev = r[0]

text = '\n'.join('\t'.join(r) for r in rows)
for pat, why in [(r'Draft CGK', 'Draft CGK material'), (r'Chakraborty', 'Draft CGK material'),
                 (r'Caryāgīti', 'Caryāgīti rows are not public until re-sourced'),
                 (r'PROVISIONAL', 'provisional rows from unpublished sources')]:
    if re.search(pat, text): fail(f'{why} present ({pat})')
for i, r in enumerate(rows, 2):
    if r[2].startswith('Jaina') and not r[3].startswith('(verse text withheld'):
        fail(f'line {i}: Paramātmaprakāśa verse text must be withheld')

ids = [re.search(r'\[([^\]]+)\]\s*$', r[1]).group(1) for r in rows if re.search(r'\[([^\]]+)\]\s*$', r[1])]
dup = {i for i in ids if ids.count(i) > 1} if len(ids) < 20000 else set()
if dup: print(f'note: {len(dup)} row ids occur more than once (repeated tokens in one verse)')
print(f'ok  data/entries.tsv: {len(rows)} rows, {len(seen)} lemmata' if ok else 'validation failed')
sys.exit(0 if ok else 1)
