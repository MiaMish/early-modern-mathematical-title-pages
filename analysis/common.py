"""Read published tables; never reconstruct or modify the released dataset."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PERIODS = ['1482–1549', '1550–1599', '1600–1649', '1650–1705']
EDITORIAL = [
    ('tp_selection', 'Selection or extraction'), ('tp_addition', 'Additions or supplementation'),
    ('tp_translation', 'Translation'), ('tp_commentary_explanation', 'Commentary or explanation'),
    ('tp_demonstration', 'Demonstrations or proofs'), ('tp_correction', 'Correction or revision'),
    ('tp_brevity', 'Brevity'), ('tp_restoration_claim', 'Restoration'),
    ('tp_philological_method', 'Philological method'), ('tp_symbolic_method', 'Symbolic or algebraic method')]
SEVEN = ['tp_restoration_claim', 'tp_philological_method', 'tp_ease', 'tp_brevity',
         'tp_commentary_explanation', 'tp_practical_application', 'tp_ancient_scholar_authority']
EUCLID = ['foundation', 'practical_foundation', 'extraction_incorporation', 'interpretation',
          'authority', 'accompanying_work', 'reorganization', 'methodological_model', 'correction_contestation']
TYPES = ['academic_educational', 'religious_ecclesiastical', 'court_household',
         'civic_public_administration', 'military_naval', 'learned_society_academy']


def read(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(out, name, rows):
    rows = list(rows)
    if not rows:
        raise ValueError('Empty output: ' + name)
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader(); w.writerows(rows)


def json_write(out, name, value):
    (out / name).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def pct(n, d):
    """One decimal, half up: matches manuscript's 45/144 and 3/48 cells."""
    return str((Decimal(n) * 100 / Decimal(d)).quantize(Decimal('.1'), rounding=ROUND_HALF_UP)) if d else ''


def period(year):
    return PERIODS[0] if year < 1550 else PERIODS[1] if year < 1600 else PERIODS[2] if year < 1650 else PERIODS[3]


class Corpus:
    def __init__(self):
        self.data = {p.stem: read(p) for p in sorted((ROOT / 'data').glob('*.csv'))}
        self.items = {r['item_id']: r for r in self.data['items']}
        self.pages = {r['item_id']: r for r in self.data['title_pages']}
        self.annotations = {(r['item_id'], r['category_id']): r for r in self.data['annotations']}
        if len(self.annotations) != len(self.data['annotations']):
            raise ValueError('Duplicate item/category decisions')
        self.active = {k for k in self.items if self.value(k, 'in_comparison_1482_1705') == 'yes'}
        self.elements = {k for k in self.active if self.items[k]['bibliographic_category'] == 'Elements'}
        self.other = self.active - self.elements
        if [len(self.items), len(self.active), len(self.elements), len(self.other)] != [805, 762, 272, 490]:
            raise ValueError('Frozen current membership changed')
        hold = json.loads((ROOT / 'scripts/inputs/temporary_corpus_hold_2026-11-23.json').read_text())['item_ids']
        exclusions = json.loads((ROOT / 'scripts/inputs/full_transcription_corpus_exclusions_2026-11-30.json').read_text())['item_ids']
        if self.active & (set(hold) | set(exclusions)) or set(self.items) - self.active != set(hold) | set(exclusions):
            raise ValueError('Inactive membership differs from author decisions')
        self.places = defaultdict(set)
        for r in self.data['item_places']:
            if r['relationship_type'] == 'printing_place': self.places[r['item_id']].add(r['place_id'])
        self.place_names = {r['place_id']: r['preferred_name'] for r in self.data['places']}
        self.adapters = defaultdict(set)
        for r in self.data['item_persons']:
            if r['relationship_type'] == 'adapter': self.adapters[r['item_id']].add(r['person_id'])

    def value(self, item, category):
        return self.annotations.get((item, category), {}).get('value', 'unassessed')

    def language(self, item):
        return ', '.join(sorted(set(s.strip() for s in self.items[item]['languages'].split(',') if s.strip()))) or 'Unknown'

    def counts(self, ids, category):
        c = Counter(self.value(k, category) for k in ids)
        return dict(total=len(ids), yes=c['yes'], no=c['no'], uncertain=c['uncertain'],
                    unknown=c['unknown'], unassessed=c['unassessed'], binary_n=c['yes'] + c['no'],
                    percent_all=pct(c['yes'], len(ids)), percent_binary=pct(c['yes'], c['yes'] + c['no']))

    def record(self, k):
        return dict(item_id=k, corpus=self.items[k]['bibliographic_category'], year=int(self.items[k]['year_start']),
                    language=self.language(k), cities='; '.join(sorted(self.place_names[p] for p in self.places[k])))
