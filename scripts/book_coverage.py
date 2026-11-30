"""Author-requested active-Elements feature: export authored readings, never infer them."""
import hashlib
import json
from corpus_membership import project_review

CID = 'tp_book_coverage_explicit'
SCHEME = 'scripts/inputs/book_coverage_scheme_2026-11-24.json'
REVIEW = 'scripts/inputs/book_coverage_review_2026-11-24.json'


def load_original(root):
    return (json.loads((root / SCHEME).read_text()),
            json.loads((root / REVIEW).read_text()))


def load(root):
    scheme, review = load_original(root)
    return scheme, project_review(root, review)


def validate_readings(root, data, scheme, review):
    categories = scheme['categories']
    if len(categories) != 1 or categories[0]['category_id'] != CID:
        raise ValueError('Expected one explicit Elements book-coverage feature')
    if review['scheme_version'] != scheme['version']:
        raise ValueError('Book-coverage scheme version differs')
    items = {r['item_id']: r for r in data['items']}
    pages = {r['item_id']: r for r in data['title_pages']}
    active = {r['item_id'] for r in data['annotations']
              if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    expected = {i for i in active if items[i]['bibliographic_category'] == 'Elements'}
    if len(expected) != 272 or set(review['items']) != expected or set(review['scope_item_ids']) != expected:
        raise ValueError('Book-coverage readings differ from the 272 active Elements items')
    prior = json.loads((root / 'scripts/inputs/semantic_review.json').read_text())['items']
    for i, entry in review['items'].items():
        value, ev = entry['value'], entry['evidence']
        if value not in categories[0]['allowed_values'] or not entry['rationale'] or not ev.get('locator'):
            raise ValueError('Invalid or unexplained book-coverage decision: ' + i)
        if entry['new_image_inspection'] is not False:
            raise ValueError('Book-coverage pass must not claim fresh image inspection: ' + i)
        path = pages[i]['transcription_path']
        text = (root / path).read_text() if path else ''
        if value == 'unassessed':
            if text or entry['transcription_sha256'] is not None or entry['prior_witness'] is not None:
                raise ValueError('Missing-evidence status differs: ' + i)
            if pages[i]['source_comparison_status'] not in {'absent', 'missing_transcription'}:
                raise ValueError('Unassessed book coverage lacks missing-source status: ' + i)
            continue
        if not text or i not in prior or pages[i]['source_comparison_status'] not in {'matched', 'corrected', 'author_verified_text'}:
            raise ValueError('Book-coverage review lacks an accepted own-item source: ' + i)
        digest = hashlib.sha256(text.encode()).hexdigest()
        if digest != entry['transcription_sha256'] or digest != prior[i]['transcription_sha256']:
            raise ValueError('Stale book-coverage transcription: ' + i)
        if entry['prior_witness'] != prior[i]['witness']:
            raise ValueError('Book-coverage prior witness differs: ' + i)
        if value in {'yes', 'uncertain'}:
            start, end = ev.get('start_offset'), ev.get('end_offset')
            if not isinstance(start, int) or not isinstance(end, int) or not 0 <= start < end <= len(text):
                raise ValueError('Book-coverage evidence offsets missing: ' + i)
            if text[start:end] != ev['wording']:
                raise ValueError('Book-coverage literal evidence differs: ' + i)
    return expected


def add_scheme(root, category):
    scheme, _ = load(root)
    entry = scheme['categories'][0]
    category(CID, 'source_reviewed', entry['label'],
             entry['definition'] + ' Exclusions: ' + entry['exclusions'],
             'enum', entry['allowed_values'],
             entry['scope'] + ' Agent readings under elements-book-coverage-1 in ' + REVIEW +
             '; no metadata inference, representative inheritance or new image inspection. Outside-scope missing rows are not negatives.')


def add_readings(root, tables, annotation, ident, evidence_links):
    scheme, review = load(root)
    validate_readings(root, tables, scheme, review)
    for i, entry in review['items'].items():
        value, ev = entry['value'], entry['evidence']
        ref = REVIEW + '#/items/' + i
        annotation(i, CID, value, 'agent_reading_elements_book_coverage_1', ref,
                   'unreviewed' if value == 'unassessed' else 'reviewed')
        tables['annotations'][-1]['notes'] = entry['rationale']
        if 'start_offset' not in ev:
            continue
        sid = ident('segment', i, 'elements-book-coverage-1', ev['start_offset'], ev['end_offset'])
        tables['segments'].append(dict(segment_id=sid, item_id=i, segment_order='',
            category_id='reviewed_wording', text=ev['wording'], start_offset=ev['start_offset'],
            end_offset=ev['end_offset'], review_status='reviewed', source_reference=ref,
            notes='Agent reading of existing own-item title transcription; book-coverage scope, prior witness and rationale in the extension input. No new image inspection.'))
        evidence_links.add((ident('ann', i, CID), sid))


def validate(root, data):
    scheme, review = load(root)
    expected = validate_readings(root, data, scheme, review)
    exported = [a for a in data['annotations'] if a['category_id'] == CID]
    if len(exported) != len(expected) or {a['item_id'] for a in exported} != expected:
        raise ValueError('Incomplete or out-of-scope book-coverage export')
    categories = [c for c in data['classification_scheme'] if c['category_id'] == CID]
    assessed = sum(e['value'] != 'unassessed' for e in review['items'].values())
    if len(categories) != 1 or categories[0]['label'] != scheme['categories'][0]['label']:
        raise ValueError('Book-coverage scheme export differs')
    if (categories[0]['coverage_items'], categories[0]['coverage_total']) != (str(assessed), str(len(expected))):
        raise ValueError('Book-coverage denominator differs from active Elements')
    segments = {s['segment_id']: s for s in data['segments']}
    links = {}
    for e in data['annotation_evidence']:
        links.setdefault(e['annotation_id'], []).append(segments[e['segment_id']])
    for a in exported:
        entry = review['items'][a['item_id']]
        ref = REVIEW + '#/items/' + a['item_id']
        if (a['value'], a['notes'], a['source_reference'], a['method'], a['review_status']) != (
                entry['value'], entry['rationale'], ref, 'agent_reading_elements_book_coverage_1',
                'unreviewed' if entry['value'] == 'unassessed' else 'reviewed'):
            raise ValueError('Book-coverage export differs from reading: ' + a['item_id'])
        spans = links.get(a['annotation_id'], [])
        if entry['value'] in {'yes', 'uncertain'}:
            ev = entry['evidence']
            if len(spans) != 1:
                raise ValueError('Book-coverage evidence link missing: ' + a['item_id'])
            s = spans[0]
            if (s['text'], s['start_offset'], s['end_offset'], s['source_reference']) != (
                    ev['wording'], str(ev['start_offset']), str(ev['end_offset']), ref):
                raise ValueError('Book-coverage exported evidence differs: ' + a['item_id'])
        elif spans:
            raise ValueError('Unexpected evidence span on missing/negative book coverage: ' + a['item_id'])
    return len(expected), len(exported)
