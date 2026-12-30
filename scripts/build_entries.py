#!/usr/bin/env python3
"""unified.py — build the PADA entry table: one row per attested occurrence.

Columns (fixed order):
  1 lemma            Apabhraṃśa headword; all spelling variants in the same cell "(var. …)";
                     rows of one lemma follow each other directly
  2 source           author, work, locus — edition/basis  [row id]
  3 label            tradition · genre  (Bauddha · Dohā | Bauddha · Tantra | Bauddha · Caryāgīti | Jaina · Dohā …)
  4 context          the whole verse/pāda, the word marked ⟨ ⟩
  5 chāyā            word chāyā ‖ verse chāyā with the equivalent marked ⟨ ⟩
  6 Tibetan / other  word equivalent ‖ verse translation (marked where found)
  7 English          word gloss ‖ verse translation
  8 dictionary       MW / PSM / DharmaMitra senses (automatic layers labelled as such)
  9 grammatical form curated note, else "(auto, per chāyā) …"
 10 discussion       status · basis · notes · commentary gloss on the word · flags [→ ADD]

Inputs: apa_glossary.tsv, apa_parallel_corpus.jsonl (pipeline exports); optional provisional
glossary/corpus; optional Jaina staging tabs (JSON arrays as returned by Sheets get_values).
Rows already curated are never altered; everything derived here is marked (auto).
"""
import argparse, csv, json, re, sys, unicodedata, collections

LABEL = {'doha': 'Bauddha · Dohā', 'tantra': 'Bauddha · Tantra (vajragīti)',
         'caryagiti': 'Bauddha · Caryāgīti', 'jaina_doha': 'Jaina · Dohā'}
STRATUM_ORDER = {'doha': 0, 'tantra': 1, 'caryagiti': 2, 'jaina_doha': 3}
SEP = ' ‖ '
WITHHELD = '(verse text withheld: edition rights pending, see docs/rights.md)'

# ---------------------------------------------------------------- normalisation
def nfc(s): return unicodedata.normalize('NFC', s or '').strip()

def strip_marks(s):
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if not unicodedata.combining(c))

def clean_form(s):
    """surface form: drop editorial brackets, punctuation, folio marks."""
    s = nfc(s)
    s = re.sub(r'\[f\.?\s*[^\]]*\]|\[R\d+\]|\[V\d+\]', '', s)
    s = s.replace('(', '').replace(')', '').replace('?', '')
    s = re.sub(r'\d+-?', '', s)                                # footnote numerals of the edition
    s = re.sub(r"[\[\]{}<>|‖,;:!?“”\"'’·\.]", '', s)
    return s.strip(' -')

def fold(s):
    """orthographic fold used to recognise variants of one word."""
    s = unicodedata.normalize('NFC', clean_form(s).lower())
    s = s.replace('ā', 'A').replace('ī', 'I').replace('ū', 'U')   # vowel length is kept
    s = s.replace('ṭ', 'T').replace('ḍ', 'D').replace('ṛ', 'D')   # retroflex stops kept apart (ṛ = ḍ in CG)
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.replace('b', 'v')
    s = re.sub(r'^y', 'j', s)                                # initial y ~ j
    s = re.sub(r'([kgcjtdpTD])h\1h', r'\1\1h', s)              # ṭhṭh → ṭṭh
    s = re.sub(r'([kgcjtdpTDvlmnsr])\1', r'\1', s)             # degeminate (aspiration kept)
    s = re.sub(r'([aeiouAIU])\1+', r'\1', s)
    s = re.sub(r'[^a-zAIUTD]', '', s)
    s = re.sub(r'(?<=[aeiAI])y(?=[aeiouAIU])', '', s)        # ya-śruti
    s = re.sub(r'(?<=[ouU])v(?=[aeiouAIU])', '', s)          # va-śruti (tihuvaṇa ~ tihuaṇa)
    return s

PRON_INITIAL = {'ta-/sa- (tad)': 'ts', 'ja- (yad)': 'jy', 'ka- (kim)': 'k', 'ea- (etad)': 'ei',
                'ima- (idam)': 'iae', 'haũ (asmad)': 'hma', 'tuhũ (yuṣmad)': 't'}

def tokens(s): return re.findall(r"[^\s|‖,;:!?/“”\"’·\.\[\]()]+", s or '')

def mark(text, word):
    """mark the first whole-token occurrence of word in text with ⟨ ⟩ (fold-tolerant)."""
    if not text or not word: return text or ''
    w = word.strip()
    m = re.search(r'(?<![\w])' + re.escape(w) + r'(?![\w])', text)
    if m: return text[:m.start()] + '⟨' + m.group(0) + '⟩' + text[m.end():]
    fw = fold(w)
    if not fw: return text
    for m in re.finditer(r"[^\s|‖,;/]+", text):
        if fold(m.group(0)) == fw:
            return text[:m.start()] + '⟨' + m.group(0) + '⟩' + text[m.end():]
    return text

# ---------------------------------------------------------------- Sanskrit side
INDECL = set('''na ca api iti eva iva yatra tatra kutra atra sarvatra tathā yathā punar punaḥ punas tu hi vā
 kim kiṃ yadi yāvat tāvat tadā yadā kadā sadā katham ittham evam nanu ataḥ tataḥ yataḥ kutaḥ iha adya
 bahiḥ antaḥ sahasā nūnam aho he bho re are kila khalu sma alam saha vinā prati anu ati upari adhaḥ ūrdham
 ūrdhvam mā no nahi naiva iti ca'''.split())

PRON = {  # Sanskrit form → (Apabhraṃśa lemma, grammatical note)
 'saḥ':('ta-/sa- (tad)','nom. sg. m.'),'sa':('ta-/sa- (tad)','nom. sg. m.'),'sā':('ta-/sa- (tad)','nom. sg. f.'),
 'tat':('ta-/sa- (tad)','nom./acc. sg. n.'),'tad':('ta-/sa- (tad)','nom./acc. sg. n.'),'tam':('ta-/sa- (tad)','acc. sg. m.'),
 'tena':('ta-/sa- (tad)','instr. sg.'),'tasya':('ta-/sa- (tad)','gen. sg.'),'tasmin':('ta-/sa- (tad)','loc. sg.'),
 'tasmāt':('ta-/sa- (tad)','abl. sg.'),'te':('ta-/sa- (tad)','nom. pl. m.'),'tāḥ':('ta-/sa- (tad)','nom. pl. f.'),
 'tān':('ta-/sa- (tad)','acc. pl. m.'),'taiḥ':('ta-/sa- (tad)','instr. pl.'),'teṣām':('ta-/sa- (tad)','gen. pl.'),
 'teṣu':('ta-/sa- (tad)','loc. pl.'),'tasyām':('ta-/sa- (tad)','loc. sg. f.'),'tām':('ta-/sa- (tad)','acc. sg. f.'),
 'yaḥ':('ja- (yad)','nom. sg. m.'),'yā':('ja- (yad)','nom. sg. f.'),'yat':('ja- (yad)','nom./acc. sg. n.'),
 'yam':('ja- (yad)','acc. sg. m.'),'yena':('ja- (yad)','instr. sg.'),'yasya':('ja- (yad)','gen. sg.'),
 'yasmin':('ja- (yad)','loc. sg.'),'ye':('ja- (yad)','nom. pl. m.'),'yeṣām':('ja- (yad)','gen. pl.'),'yān':('ja- (yad)','acc. pl. m.'),
 'kaḥ':('ka- (kim)','nom. sg. m.'),'kā':('ka- (kim)','nom. sg. f.'),'kena':('ka- (kim)','instr. sg.'),'kasya':('ka- (kim)','gen. sg.'),
 'eṣaḥ':('ea- (etad)','nom. sg. m.'),'eṣa':('ea- (etad)','nom. sg. m.'),'eṣā':('ea- (etad)','nom. sg. f.'),'etat':('ea- (etad)','nom./acc. sg. n.'),
 'etad':('ea- (etad)','nom./acc. sg. n.'),'etena':('ea- (etad)','instr. sg.'),'etasya':('ea- (etad)','gen. sg.'),'ete':('ea- (etad)','nom. pl. m.'),
 'ayam':('ima- (idam)','nom. sg. m.'),'iyam':('ima- (idam)','nom. sg. f.'),'idam':('ima- (idam)','nom./acc. sg. n.'),'anena':('ima- (idam)','instr. sg.'),
 'asya':('ima- (idam)','gen. sg.'),'asmin':('ima- (idam)','loc. sg.'),'ime':('ima- (idam)','nom. pl.'),
 'aham':('haũ (asmad)','nom. sg.'),'ahaṃ':('haũ (asmad)','nom. sg.'),'mām':('haũ (asmad)','acc. sg.'),'māṃ':('haũ (asmad)','acc. sg.'),
 'mayā':('haũ (asmad)','instr. sg.'),'mama':('haũ (asmad)','gen. sg.'),'me':('haũ (asmad)','gen./dat. sg.'),'mayi':('haũ (asmad)','loc. sg.'),
 'vayam':('haũ (asmad)','nom. pl.'),'asmākam':('haũ (asmad)','gen. pl.'),
 'tvam':('tuhũ (yuṣmad)','nom. sg.'),'tvaṃ':('tuhũ (yuṣmad)','nom. sg.'),'tvām':('tuhũ (yuṣmad)','acc. sg.'),'tvāṃ':('tuhũ (yuṣmad)','acc. sg.'),
 'tvayā':('tuhũ (yuṣmad)','instr. sg.'),'tava':('tuhũ (yuṣmad)','gen. sg.'),'tvayi':('tuhũ (yuṣmad)','loc. sg.'),
 'yūyam':('tuhũ (yuṣmad)','nom. pl.'),'yuṣmākam':('tuhũ (yuṣmad)','gen. pl.'),
}

VERB_SK = [  # (ending, note) — checked longest first
 ('iṣyanti','3 pl. fut.'),('iṣyati','3 sg. fut.'),('syati','3 sg. fut.'),('ṣyati','3 sg. fut.'),
 ('yante','3 pl. pass.'),('yate','3 sg. pass.'),('anti','3 pl. pres.'),('ati','3 sg. pres.'),
 ('āmaḥ','1 pl. pres.'),('āmi','1 sg. pres.'),('asi','2 sg. pres.'),('antu','3 pl. impv.'),('atu','3 sg. impv.'),
 ('ayasva','2 sg. impv. mid.'),('asva','2 sg. impv. mid.'),('adhvam','2 pl. impv. mid.'),('ata','2 pl. impv.'),
 ('ate','3 sg. pres. mid.'),('ante','3 pl. pres. mid.'),('et','3 sg. opt.'),('eyuḥ','3 pl. opt.'),
 ('itvā','absolutive'),('tvā','absolutive'),('tya','absolutive'),('itum','infinitive'),('tum','infinitive'),
 ('amāna','pres. part. mid.'),('amānaḥ','pres. part. mid., nom. sg. m.'),
 ('antaḥ','pres. part., nom. pl. m.'),('an','pres. part., nom. sg. m.'),
 ('itaḥ','p.p.p., nom. sg. m.'),('itam','p.p.p., nom./acc. sg.'),('itā','p.p.p., nom. sg. f.'),
]
NOUN_SK = [
 ('ebhyaḥ','dat./abl. pl.'),('ānām','gen. pl.'),('āṇām','gen. pl.'),('īnām','gen. pl.'),('ūnām','gen. pl.'),
 ('āyāḥ','gen./abl. sg. f.'),('āyām','loc. sg. f.'),('ābhiḥ','instr. pl. f.'),('ibhiḥ','instr. pl.'),
 ('asya','gen. sg.'),('eṇa','instr. sg.'),('ena','instr. sg.'),('aiḥ','instr. pl.'),('eṣu','loc. pl.'),('āsu','loc. pl. f.'),
 ('ayā','instr. sg. f.'),('āya','dat. sg.'),('āt','abl. sg.'),('ān','acc. pl. m.'),('āni','nom./acc. pl. n.'),
 ('ināḥ','—'),('inā','instr. sg.'),('unā','instr. sg.'),('ayaḥ','nom. pl.'),('avaḥ','nom. pl.'),
 ('āḥ','nom. pl. (or nom. sg. f.)'),('aḥ','nom. sg. m.'),('am','nom./acc. sg.'),('aṃ','nom./acc. sg.'),
 ('iḥ','nom. sg.'),('uḥ','nom. sg.'),('im','acc. sg.'),('um','acc. sg.'),('au','loc. sg. / nom. du.'),
 ('e','loc. sg.'),('ām','acc. sg. f.'),
]
IMPV2 = set('''kuru śṛṇu jahi ehi dehi gaccha paśya tiṣṭha uttiṣṭha tyaja muñca bhaja smara jānīhi viddhi
 bhaṇa vada kathaya cintaya dhāraya pibа piba khāda nṛtya hara kara'''.split())
VERBISH = re.compile(r'(ti|nti|mi|si|tu|ntu|tvā|tya|tum|yate|yante|asva|adhvam|ata|et)$')

def sk_head(w):
    w = nfc(w).split()[0] if nfc(w) else ''
    w = re.sub(r'[()\[\]*?]', '', w)
    w = w.split('/')[0]
    return w

def sk_analyse(chaya):
    """→ (pos, stem, note). pos ∈ {'indecl','pron','verb','noun',''}"""
    w = sk_head(chaya)
    if not w: return '', '', ''
    lw = w.lower()
    if lw in PRON: return 'pron', PRON[lw][0], PRON[lw][1]
    if lw in INDECL: return 'indecl', lw, 'indecl.'
    if lw in IMPV2: return 'verb', lw, '2 sg. impv.'
    if lw.endswith('aya') and len(lw) > 5: return 'verb', lw[:-3], '2 sg. impv. (caus.)'
    for end, note in VERB_SK:
        if lw.endswith(end) and len(lw) - len(end) >= 2:
            return 'verb', lw[:-len(end)], note
    for end, note in NOUN_SK:
        if lw.endswith(end) and len(lw) - len(end) >= 2:
            stem = lw[:-len(end)]
            if end in ('iḥ','im','inā','ayaḥ','ibhiḥ','īnām'): stem += 'i'
            elif end in ('uḥ','um','unā','avaḥ','ūnām'): stem += 'u'
            elif end in ('ayā','āyāḥ','āyām','ābhiḥ','āsu','ām','āḥ'): stem += 'ā'
            else: stem += 'a'
            return 'noun', stem, note
    return 'noun', lw, ''

# ---------------------------------------------------------------- Apabhraṃśa side
APA_VERB_END = ['ijjaï','ijjai','ijjahĩ','esaï','issaï','ihaï','ihii','eppiṇu','eviṇu','eppi','evi','avi','ivi',
 'anti','aṃti','enti','eṃti','antu','ahĩ','ahiṃ','ahu','aha','ami','āmi','asi','ahi','aü','aï','ai','ei','eï',
 'iu','ia','iya','ijja','anta','aṃta','amāṇa','ante','aṃte','ia','u','e','i','a']
APA_NOUN_END = ['āhã','ahã','ahĩ','ahiṃ','ehĩ','ehiṃ','ehi','ahi','āṇa','ahu','aho','ahũ','assu','asu','aha',
 'eṇa','eṇaṃ','ẽ','eṃ','e','aĩ','aiṃ','āiṃ','u','o','ā','aü','aṃ','a']

def apa_lemma(form, pos, sk_stem):
    f = clean_form(form)
    low = f.lower()
    if not low: return ''
    if pos == 'pron':
        if strip_marks(low)[:1] in PRON_INITIAL.get(sk_stem, ''): return sk_stem
        pos, sk_stem = 'noun', ''              # chāyā misaligned: lemmatise from the form alone
    if pos == 'indecl' or len(low) <= 3: return low
    if pos == 'verb':
        for e in APA_VERB_END:
            if low.endswith(e) and len(low) - len(e) >= 2:
                return low[:-len(e)] + '-'
        return low + '-'
    # nominal: keep the Sanskrit stem class vowel
    cls = sk_stem[-1] if sk_stem else 'a'
    if cls in 'iu' and low.endswith(cls): return low
    for e in APA_NOUN_END:
        if low.endswith(e) and len(low) - len(e) >= 2:
            base = low[:-len(e)]
            if cls == 'ā': return base + 'ā'
            if cls in 'iu': return base + cls
            return base + 'a'
    return low

# ---------------------------------------------------------------- helpers
def verse_id(gid):
    m = re.match(r'(DO-Saraha-A\d+)', gid)
    if m: return m.group(1)
    return re.sub(r'-(P)?\d+$', '', gid)

def split_gloss(s):
    """english_gloss of the pipeline glossary: 'MW: …', 'DM: …', 'PSM: …' are automatic
    dictionary/MT layers; anything else is a curated gloss."""
    s = nfc(s).strip('"')
    if not s: return '', ''
    if re.match(r'(MW|DM|PSM|CDIAL)\s*:', s): return '', s
    return s, ''

def comm_snippet(comm, form, chaya, maxlen=260):
    if not comm: return ''
    cands = [clean_form(form)]
    w = sk_head(chaya)
    if w and len(w) > 2: cands.append(w)
    for c in cands:
        if not c or len(c) < 2: continue
        m = re.search(r'(?<![\w])' + re.escape(c) + r'(?![\w])', comm)
        if not m: continue
        a = comm.rfind('|', 0, m.start()); a = 0 if a < 0 else a + 1
        b = comm.find('|', m.end()); b = len(comm) if b < 0 else b
        if b - a < 40:                              # take the following segment too
            b2 = comm.find('|', b + 1); b = len(comm) if b2 < 0 else b2
        seg = re.sub(r'\[\^\d+\]', '', comm[a:b]).strip()
        if len(seg) > maxlen:
            s0 = max(0, m.start() - a - maxlen // 2)
            seg = '…' + seg[s0:s0 + maxlen].strip() + '…'
        return seg
    return ''

def src_string(v, gid):
    if not v: return f'[{gid}]'
    parts = []
    head = ', '.join(x for x in [v.get('author',''), v.get('work',''), v.get('locus','')] if x)
    if head: parts.append(head)
    if v.get('source'): parts.append(v['source'])
    return ' — '.join(parts) + f'  [{gid}]'

# ---------------------------------------------------------------- build
def build(a):
    corpus = {}
    for p in [a.corpus] + (a.prov_corpus or []):
        for l in open(p, encoding='utf-8'):
            if l.strip():
                r = json.loads(l); corpus[r['id']] = r
    rows = []
    def add(stratum, gid, form, chaya, tib, gloss_word, dict_sense, gram, basis, status, notes, v,
            ctx=None, vchaya=None, vtib=None, veng=None, comm=None, extra_src=None):
        if a.rights == 'repo':                       # docs/rights.md of JS198509/apabhramsa-corpus
            if stratum == 'caryagiti' or status == 'PROVISIONAL':
                return                               # Draft CGK / unpublished source: not public
            if stratum == 'jaina_doha':              # verse text withheld (edition rights pending)
                ctx, vchaya, vtib, veng, comm = WITHHELD, '', '', '', ''
        ctx = ctx if ctx is not None else (v or {}).get('apa', '')
        vchaya = vchaya if vchaya is not None else (v or {}).get('sanskrit', '')
        vtib = vtib if vtib is not None else (v or {}).get('tibetan', '')
        veng = veng if veng is not None else (v or {}).get('english', '')
        comm = comm if comm is not None else (v or {}).get('commentary_sanskrit', '')
        pos, stem, sknote = sk_analyse(chaya)
        cf = clean_form(form)
        if pos == 'verb' and re.search(r'(pres|impv|fut|opt|pass)', sknote) and re.search(r'[īāoṃ]$', cf):
            pos, stem, sknote = 'noun', '', ''          # finite-verb chāyā against a nominal-looking form
        lem = apa_lemma(form, pos, stem)
        wchaya = nfc(chaya)
        cell_chaya = SEP.join(x for x in [wchaya, mark(nfc(vchaya), sk_head(chaya))] if x)
        wt = nfc(tib)
        vt = nfc(vtib)
        if v and v.get('tib_mode') and not vt: vt = f"({v['tib_mode']})"
        cell_tib = SEP.join(x for x in [wt, mark(vt, wt) if wt and wt in vt else vt] if x)
        cell_eng = SEP.join(x for x in [nfc(gloss_word), nfc(veng)] if x)
        if gram: g = nfc(gram)
        elif sknote: g = f'(auto, per chāyā) {sknote}' + ('' if pos != 'verb' else '')
        else: g = ''
        disc = [f'status: {status}' if status else '']
        if basis: disc.append(f'basis: {nfc(basis)}')
        if notes: disc.append(nfc(notes))
        sn = comm_snippet(comm, form, chaya)
        if sn: disc.append(f'comm.: {sn}')
        if v is not None and not nfc(vchaya) and ctx != WITHHELD:
            disc.append('[→ ADD] source record has no verse chāyā (check whether the context field carries it)')
        if stratum == 'caryagiti': disc.append('sandhyābhāṣā: chāyā = the decoding in Munidatta’s commentary, not lexical equivalence')
        if status == 'PROVISIONAL': disc.append('NOT FOR EXPORT (unpublished source)')
        rows.append(dict(stratum=stratum, gid=gid, form=clean_form(form), pos=pos, skstem=stem,
                         lem=lem, source=extra_src or src_string(v, gid), label=LABEL.get(stratum, stratum),
                         context=mark(nfc(ctx), clean_form(form)), chaya=cell_chaya, tib=cell_tib,
                         eng=cell_eng, dict=nfc(dict_sense), gram=g, disc=' · '.join(x for x in disc if x)))

    # Bauddha strata (and anything else) from the pipeline glossary
    jaina_from_staging = bool(a.jaina_terms)
    for p in [a.glossary] + (a.prov_glossary or []):
        with open(p, encoding='utf-8') as fh:
            for i, r in enumerate(csv.reader(fh, delimiter='\t', quoting=csv.QUOTE_NONE)):
                if not r or r[0] == 'stratum': continue
                r += [''] * (9 - len(r))
                stratum, gid, locus, form, chaya, tib, eg, basis, status = r[:9]
                if stratum == 'jaina_doha' and jaina_from_staging: continue
                gw, ds = split_gloss(eg)
                v = corpus.get(verse_id(gid))
                add(stratum, gid, form, chaya, tib, gw, ds, '', basis, status, '', v,
                    extra_src=None if v else f'{nfc(locus)}  [{gid}]')

    # Jaina stratum from the Paramātmaprakāśa staging tabs (richer, newer)
    if jaina_from_staging:
        terms = json.load(open(a.jaina_terms, encoding='utf-8'))
        verses = {}
        if a.jaina_verses:
            for r in json.load(open(a.jaina_verses, encoding='utf-8'))[1:]:
                r += [''] * (11 - len(r)); verses[r[0]] = r
        cnt = collections.Counter()
        curated = {(r[1], r[2]) for r in terms[1:] if len(r) > 9 and r[9] == 'CURATED'}
        for r in terms[1:]:
            r += [''] * (11 - len(r))
            _, locus, form, chaya, gloss, gram, basis, mrange, inglo, status, notes = r[:11]
            if not form: continue
            if status != 'CURATED' and (locus, form) in curated: continue   # superseded by a curated row
            if status != 'CURATED' and gloss:                                 # automatic MW sense
                mrange = '; '.join(x for x in [f'MW (auto): {gloss}', mrange] if x); gloss = ''
            cnt[locus] += 1
            gid = nfc(inglo).split()[0] if inglo and inglo.startswith('JD-') else f'JD-PP-{locus}-s{cnt[locus]:02d}'
            v = corpus.get(f'JD-PP-{locus}')
            vr = verses.get(locus)
            src = (f'Yogīndu (Joindu), Paramātmaprakāśa {locus} — ed. Upadhye (RJS), Apa. image-proofread; '
                   f'Brahmadeva’s Vṛtti  [{gid}]')
            add('jaina_doha', gid, form, chaya, '', gloss, mrange, gram, basis, status, notes, v,
                ctx=(vr[2] if vr and vr[2] else None), vchaya=(vr[4] if vr and vr[4] else None),
                veng=(vr[5] if vr and vr[5] else None), extra_src=src)

    # ------------------------------------------------ lemma grouping (variants together)
    groups = collections.defaultdict(list)
    for r in rows:
        key = (fold(r['lem']) or fold(r['form']), 'V' if r['pos'] == 'verb' else 'N')
        groups[key].append(r)
    # split nominal homographs whose chāyā stems differ (bhava / bhaya); verbs and particles are
    # not split, since their chāyās often use synonyms (bhaṇaï = bhaṇati / bravīti)
    def skkey(r):
        if r['pos'] != 'noun' or not r['skstem']: return ''
        k = unicodedata.normalize('NFC', r['skstem'].lower())
        k = k.replace('ṃ', 'm')
        return k[:-1] if len(k) > 3 and k[-1] in 'aāiīuū' else k
    final = []
    for key, rs in groups.items():
        clusters = []                                       # [(set of sk keys, rows)]
        nokey = []
        for r in rs:
            k = skkey(r)
            if not k: nokey.append(r); continue
            for ks, rr in clusters:
                if any(k == x or (len(min(k, x, key=len)) >= 3 and (k.startswith(x) or x.startswith(k))) for x in ks):
                    ks.add(k); rr.append(r); break
            else:
                clusters.append(({k}, [r]))
        if clusters:
            max(clusters, key=lambda c: len(c[1]))[1].extend(nokey)   # rows without chāyā → largest
        else:
            clusters = [(set(), nokey)]
        for _, rr in clusters:
            spell = collections.Counter(r['lem'] for r in rr if r['lem'])
            head = spell.most_common(1)[0][0] if spell else rr[0]['form']
            variants = sorted({r['lem'] for r in rr if r['lem'] and r['lem'] != head})
            attested = sorted({r['form'] for r in rr if r['form']})
            cell = head + (f' (var. {", ".join(variants)})' if variants else '')
            cell += f'  — forms: {", ".join(attested)}' if len(attested) > 1 else ''
            for r in rr:
                r['lemma_cell'] = cell
                r['sortkey'] = (strip_marks(head), head, cell, strip_marks(r['form']), STRATUM_ORDER.get(r['stratum'], 9), r['gid'])
                final.append(r)
    final.sort(key=lambda r: r['sortkey'])
    return final

COLS = ['lemma', 'source', 'label', 'context', 'chāyā (word ‖ verse)', 'Tibetan / other languages (word ‖ verse)',
        'English (word ‖ verse)', 'dictionary entries', 'grammatical form', 'discussion']

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--glossary', required=True); ap.add_argument('--corpus', required=True)
    ap.add_argument('--prov-glossary', action='append'); ap.add_argument('--prov-corpus', action='append')
    ap.add_argument('--jaina-terms'); ap.add_argument('--jaina-verses')
    ap.add_argument('--out', required=True, help='basename; writes .tsv and .xlsx')
    ap.add_argument('--public', action='store_true', help='drop PROVISIONAL rows')
    ap.add_argument('--rights', choices=['internal', 'repo'], default='internal',
                    help="'repo' applies the public repository's rights policy: no Caryāgīti rows "
                         "(Draft CGK), no PROVISIONAL rows, no Paramātmaprakāśa verse text")
    ap.add_argument('--no-xlsx', action='store_true')
    a = ap.parse_args()
    rows = build(a)
    if a.public: rows = [r for r in rows if 'PROVISIONAL' not in r['disc']]
    keys = ['lemma_cell', 'source', 'label', 'context', 'chaya', 'tib', 'eng', 'dict', 'gram', 'disc']
    with open(a.out + '.tsv', 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', quoting=csv.QUOTE_MINIMAL, lineterminator='\n')
        w.writerow(COLS)
        for r in rows: w.writerow([r[k].replace('\t', ' ').replace('\n', ' ') for k in keys])
    try:
        if a.no_xlsx: raise ImportError
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        from openpyxl.utils import get_column_letter
        wb = Workbook(); ws = wb.active; ws.title = 'Entries'
        ws.append(COLS)
        for r in rows: ws.append([r[k] for k in keys])
        widths = [26, 38, 18, 50, 48, 44, 44, 40, 24, 60]
        for i, wdt in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = wdt
        for c in ws[1]:
            c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='4B2142')
            c.alignment = Alignment(wrap_text=True, vertical='top')
        top = Alignment(wrap_text=True, vertical='top')
        for row in ws.iter_rows(min_row=2):
            for c in row: c.alignment = top
        ws.freeze_panes = 'B2'; ws.auto_filter.ref = ws.dimensions
        wb.save(a.out + '.xlsx')
    except ImportError:
        if not a.no_xlsx: print('openpyxl missing: xlsx skipped', file=sys.stderr)
    c = collections.Counter(r['label'] for r in rows)
    print(len(rows), 'rows;', len({r['lemma_cell'] for r in rows}), 'lemmata;', dict(c))

if __name__ == '__main__':
    main()
