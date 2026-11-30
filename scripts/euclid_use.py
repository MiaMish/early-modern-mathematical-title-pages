"""Scoped Euclid-use extension: validate authored inputs, never infer classifications."""
import hashlib
import json

SCHEME = 'scripts/inputs/euclid_use_scheme_2026-11-23.json'
REVIEW = 'scripts/inputs/euclid_use_review_2026-11-23.json'


def load(root):
    return (json.loads((root / SCHEME).read_text()),
            json.loads((root / REVIEW).read_text()))


def validate(root, data):
    scheme, review = load(root)
    categories = {c['category_id']: c for c in scheme['categories']}
    if len(categories) != 9 or not all(c.startswith('euclid_use_') for c in categories):
        raise ValueError('Euclid-use extension must have nine scoped functions')
    items = {r['item_id']: r for r in data['items']}
    pages = {r['item_id']: r for r in data['title_pages']}
    decisions = {(a['item_id'], a['category_id']): a for a in data['annotations']}
    expected = {i for i, item in items.items()
                if item['bibliographic_category'] == 'other mathematical book'
                and decisions[(i, 'in_comparison_1482_1705')]['value'] == 'yes'
                and decisions.get((i, 'tp_euclid_named'), {}).get('value') == 'yes'}
    if set(review['items']) != expected or set(review['scope_item_ids']) != expected or len(expected) != 52:
        raise ValueError('Euclid-use readings differ from active explicitly named other-mathematics population')
    exported = [a for a in data['annotations'] if a['category_id'].startswith('euclid_use_')]
    if len(exported) != len(expected) * len(categories):
        raise ValueError('Incomplete or out-of-scope Euclid-use export')
    prior = json.loads((root / 'scripts/inputs/semantic_review.json').read_text())['items']
    scheme_rows = {c['category_id']: c for c in data['classification_scheme']}
    evidence_links = {(e['annotation_id'], e['segment_id']) for e in data['annotation_evidence']}
    segments = {s['segment_id']: s for s in data['segments']}
    for cid, category in categories.items():
        if scheme_rows[cid]['label'] != category['label']:
            raise ValueError('Euclid-use scheme label differs: ' + cid)
    for i, item in review['items'].items():
        text = (root / pages[i]['transcription_path']).read_text()
        if hashlib.sha256(text.encode()).hexdigest() != item['transcription_sha256']:
            raise ValueError('Stale Euclid-use transcription: ' + i)
        if item['prior_witness'] != prior[i]['witness'] or item['new_image_inspection'] is not False:
            raise ValueError('Euclid-use witness or inspection claim differs: ' + i)
        if set(item['decisions']) != set(categories) or not item['reading_note']:
            raise ValueError('Incomplete Euclid-use reading: ' + i)
        for cid, decision in item['decisions'].items():
            ev, value = decision['evidence'], decision['value']
            if value not in categories[cid]['allowed_values'] or not decision['rationale']:
                raise ValueError('Invalid Euclid-use decision: ' + i + '/' + cid)
            if not (ev.get('wording') if value in {'yes', 'uncertain'} else ev.get('locator')):
                raise ValueError('Euclid-use evidence missing: ' + i + '/' + cid)
            ref = REVIEW + '#/items/' + i + '/decisions/' + cid
            actual = decisions[(i, cid)]
            if actual['value'] != value or actual['source_reference'] != ref or actual['notes'] != decision['rationale']:
                raise ValueError('Euclid-use export differs: ' + i + '/' + cid)
            if 'start_offset' in ev:
                if text[ev['start_offset']:ev['end_offset']] != ev['wording']:
                    raise ValueError('Euclid-use literal offsets differ: ' + i + '/' + cid)
                matches = [s for a, s in evidence_links if a == actual['annotation_id']]
                if len(matches) != 1 or segments[matches[0]]['text'] != ev['wording']:
                    raise ValueError('Euclid-use evidence link missing: ' + i + '/' + cid)
            if ev.get('prior_evidence_reference'):
                source_cid = ev['prior_evidence_reference'].split('/decisions/')[1].split('/')[0]
                original = prior[i]['decisions'][source_cid]['evidence']
                if any(ev.get(k) != v for k, v in original.items()) or not item['prior_witness'].get('image_sha256'):
                    raise ValueError('Euclid-use prior image-only evidence differs: ' + i + '/' + cid)
    return len(expected), len(exported)
