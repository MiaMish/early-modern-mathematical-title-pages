"""Author-requested explicit Clavius source relationship; export retained readings and evidence."""
import hashlib
import json
from corpus_membership import project_review

CID = 'tp_clavius_source_following'
REFERENCE_CID = 'has_clavius_reference'
SCHEME = 'scripts/inputs/clavius_following_scheme_2026-11-25.json'
REVIEW = 'scripts/inputs/clavius_following_review_2026-11-25.json'


def load_original(root):
    return (json.loads((root / SCHEME).read_text()),
            json.loads((root / REVIEW).read_text()))


def load(root):
    scheme, review = load_original(root)
    return scheme, project_review(root, review)


def validate_readings(root, data, scheme, review):
    categories = [c for c in scheme['categories'] if c['category_id'] == CID]
    if len(categories) != 1 or {c['category_id'] for c in scheme['categories']} != {CID, REFERENCE_CID}:
        raise ValueError('Expected broad Clavius reference and narrow source-following categories')
    if review['scheme_version'] != scheme['version']:
        raise ValueError('Clavius-following scheme version differs')
    items = {r['item_id']: r for r in data['items']}
    pages = {r['item_id']: r for r in data['title_pages']}
    active = {r['item_id'] for r in data['annotations']
              if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    expected = {i for i in active if items[i]['bibliographic_category'] == 'Elements'}
    if len(expected) != 272 or set(review['items']) != expected or set(review['scope_item_ids']) != expected:
        raise ValueError('Clavius-following readings differ from the 272 active Elements items')
    prior = json.loads((root / 'scripts/inputs/semantic_review.json').read_text())['items']
    for i, entry in review['items'].items():
        value, ev = entry['value'], entry['evidence']
        if value not in categories[0]['allowed_values'] or not entry['rationale'] or not ev.get('locator'):
            raise ValueError('Invalid or unexplained Clavius-following decision: ' + i)
        if entry['new_image_inspection'] is not False:
            raise ValueError('Clavius-following pass must not claim fresh image inspection: ' + i)
        path = pages[i]['transcription_path']
        text = (root / path).read_text() if path else ''
        if value == 'unassessed':
            if text or entry['transcription_sha256'] is not None or entry['prior_witness'] is not None:
                raise ValueError('Missing-evidence status differs: ' + i)
            if pages[i]['source_comparison_status'] not in {'absent', 'missing_transcription'}:
                raise ValueError('Unassessed Clavius following lacks missing-source status: ' + i)
            continue
        if not text or i not in prior or pages[i]['source_comparison_status'] not in {'matched', 'corrected', 'author_verified_text'}:
            raise ValueError('Clavius-following review lacks an accepted own-item source: ' + i)
        digest = hashlib.sha256(text.encode()).hexdigest()
        if digest != entry['transcription_sha256'] or digest != prior[i]['transcription_sha256']:
            raise ValueError('Stale Clavius-following transcription: ' + i)
        if entry['prior_witness'] != prior[i]['witness']:
            raise ValueError('Clavius-following prior witness differs: ' + i)
        if value in {'yes', 'uncertain'}:
            start, end = ev.get('start_offset'), ev.get('end_offset')
            if not isinstance(start, int) or not isinstance(end, int) or not 0 <= start < end <= len(text):
                raise ValueError('Clavius-following evidence offsets missing: ' + i)
            if text[start:end] != ev['wording']:
                raise ValueError('Clavius-following literal evidence differs: ' + i)
    return expected


def add_scheme(root, category):
    scheme, _ = load(root)
    entry = next(c for c in scheme['categories'] if c['category_id'] == CID)
    category(CID, 'source_reviewed', entry['label'],
             entry['definition'] + ' Exclusions: ' + entry['exclusions'],
             'enum', entry['allowed_values'],
             entry['scope'] + ' Agent readings under clavius-following-1 in ' + REVIEW +
             '; no metadata inference, representative inheritance or new image inspection. Outside-scope missing rows are not negatives.')
    broad = next(c for c in scheme['categories'] if c['category_id'] == REFERENCE_CID)
    category(REFERENCE_CID, 'named_references', broad['label'],
             broad['definition'] + ' Exclusions: ' + broad['exclusions'], 'enum', broad['allowed_values'],
             broad['scope'] + ' Screened own-item readings and evidence in ' + REVIEW + '; bare authorship qualifies. No source-following inference from a bare name.')


def add_readings(root, tables, annotation, ident, evidence_links, persons):
    scheme, review = load(root)
    validate_readings(root, tables, scheme, review)
    for i, entry in review['items'].items():
        value, ev = entry['value'], entry['evidence']
        ref = REVIEW + '#/items/' + i
        annotation(i, CID, value, 'agent_reading_clavius_following_1', ref,
                   'unreviewed' if value == 'unassessed' else 'reviewed')
        tables['annotations'][-1]['notes'] = entry['rationale']
        if 'start_offset' not in ev:
            continue
        sid = ident('segment', i, 'clavius-following-1', ev['start_offset'], ev['end_offset'])
        tables['segments'].append(dict(segment_id=sid, item_id=i, segment_order='',
            category_id='reviewed_wording', text=ev['wording'], start_offset=ev['start_offset'],
            end_offset=ev['end_offset'], review_status='reviewed', source_reference=ref,
            notes='Agent reading of existing own-item title transcription; Clavius-following scope, prior witness and rationale in the extension input. No new image inspection.'))
        evidence_links.add((ident('ann', i, CID), sid))
        if value == 'yes':
            pid = ident('person', 'Christopher Clavius')
            if pid not in persons:
                raise ValueError('Existing Clavius person identity missing')
            tables['item_persons'].append(dict(item_id=i, person_id=pid,
                relationship_type='source_author', name_as_recorded='Christopher Clavius',
                role_as_recorded=ev['wording'], adapter_profile_id='', adapter_profile_label='',
                evidence_segment_id=sid, source_reference=ref, review_status='reviewed',
                notes=entry['subtype'] + ': ' + entry['rationale'] +
                ' Agent interpretation of explicit named source dependence, not adapter authorship or verified textual genealogy.'))



def validate(root, data):
    scheme, review = load(root)
    expected = validate_readings(root, data, scheme, review)
    exported = [a for a in data['annotations'] if a['category_id'] == CID]
    if len(exported) != len(expected) or {a['item_id'] for a in exported} != expected:
        raise ValueError('Incomplete or out-of-scope Clavius-following export')
    categories = [c for c in data['classification_scheme'] if c['category_id'] == CID]
    assessed = sum(e['value'] != 'unassessed' for e in review['items'].values())
    if len(categories) != 1 or categories[0]['label'] != next(c for c in scheme['categories'] if c['category_id'] == CID)['label']:
        raise ValueError('Clavius-following scheme export differs')
    if (categories[0]['coverage_items'], categories[0]['coverage_total']) != (str(assessed), str(len(expected))):
        raise ValueError('Clavius-following denominator differs from active Elements')
    segments = {s['segment_id']: s for s in data['segments']}
    links = {}
    for e in data['annotation_evidence']:
        links.setdefault(e['annotation_id'], []).append(segments[e['segment_id']])
    for a in exported:
        entry = review['items'][a['item_id']]
        ref = REVIEW + '#/items/' + a['item_id']
        if (a['value'], a['notes'], a['source_reference'], a['method'], a['review_status']) != (
                entry['value'], entry['rationale'], ref, 'agent_reading_clavius_following_1',
                'unreviewed' if entry['value'] == 'unassessed' else 'reviewed'):
            raise ValueError('Clavius-following export differs from reading: ' + a['item_id'])
        spans = links.get(a['annotation_id'], [])
        if entry['value'] in {'yes', 'uncertain'}:
            ev = entry['evidence']
            if len(spans) != 1:
                raise ValueError('Clavius-following evidence link missing: ' + a['item_id'])
            s = spans[0]
            if (s['text'], s['start_offset'], s['end_offset'], s['source_reference']) != (
                    ev['wording'], str(ev['start_offset']), str(ev['end_offset']), ref):
                raise ValueError('Clavius-following exported evidence differs: ' + a['item_id'])
        elif spans:
            raise ValueError('Unexpected evidence span on missing/negative Clavius following: ' + a['item_id'])
    positives = {i for i, e in review['items'].items() if e['value'] == 'yes'}
    relations = [r for r in data['item_persons'] if r['source_reference'].startswith(REVIEW + '#/items/') and not r['source_reference'].endswith('/reference')]
    if len(relations) != len(positives) or {r['item_id'] for r in relations} != positives:
        raise ValueError('Clavius source-author relationships differ from positives')
    clavius = {r['person_id'] for r in data['persons'] if r['preferred_name'] == 'Christopher Clavius'}
    for r in relations:
        entry = review['items'][r['item_id']]
        if r['relationship_type'] != 'source_author' or r['person_id'] not in clavius:
            raise ValueError('Invalid Clavius source-author identity/role')
        s = segments[r['evidence_segment_id']]
        if r['role_as_recorded'] != entry['evidence']['wording'] or s['text'] != r['role_as_recorded']:
            raise ValueError('Clavius person-link evidence differs')
    return len(expected), len(exported)


def add_reference_readings(root, tables, annotation, ident, evidence_links, persons):
    scheme, review = load(root)
    for i, entry in review['items'].items():
        decision = entry['reference']
        value, ev = decision['value'], decision['evidence']
        ref = REVIEW + '#/items/' + i + '/reference'
        annotation(i, REFERENCE_CID, value, 'agent_reading_clavius_reference_1', ref,
                   'unreviewed' if value == 'unassessed' else 'reviewed')
        tables['annotations'][-1]['notes'] = decision['rationale']
        if 'start_offset' not in ev:
            continue
        sid = ident('segment', i, 'clavius-reference-1', ev['start_offset'], ev['end_offset'])
        tables['segments'].append(dict(segment_id=sid, item_id=i, segment_order='',
            category_id='reviewed_wording', text=ev['wording'], start_offset=ev['start_offset'],
            end_offset=ev['end_offset'], review_status='reviewed', source_reference=ref,
            notes='Explicit Clavius name/context in existing selected title text; broad reference includes own authorship. No fresh image inspection.'))
        evidence_links.add((ident('ann', i, REFERENCE_CID), sid))
        if decision['subtype'] == 'own_authorship':
            pid = ident('person', 'Christopher Clavius')
            if pid not in persons:
                raise ValueError('Existing Clavius identity missing')
            tables['item_persons'].append(dict(item_id=i, person_id=pid,
                relationship_type='author_presenter', name_as_recorded='Christopher Clavius',
                role_as_recorded=ev['wording'], adapter_profile_id='', adapter_profile_label='',
                evidence_segment_id=sid, source_reference=ref, review_status='reviewed',
                notes='Title-page author attribution to Clavius; broad reference, not a claim that another adapter follows him.'))


def validate_reference(root, data):
    scheme, review = load(root)
    expected = set(review['items'])
    category = next(c for c in scheme['categories'] if c['category_id'] == REFERENCE_CID)
    annotations = [a for a in data['annotations'] if a['category_id'] == REFERENCE_CID]
    if len(annotations) != len(expected) or {a['item_id'] for a in annotations} != expected:
        raise ValueError('Broad Clavius reference membership differs')
    segments = {s['segment_id']: s for s in data['segments']}
    links = {}
    for e in data['annotation_evidence']:
        links.setdefault(e['annotation_id'], []).append(segments[e['segment_id']])
    people = {p['person_id'] for p in data['persons'] if p['preferred_name'] == 'Christopher Clavius'}
    for a in annotations:
        i = a['item_id']; d = review['items'][i]['reference']; ev = d['evidence']
        ref = REVIEW + '#/items/' + i + '/reference'
        if d['value'] not in category['allowed_values'] or (a['value'],a['notes'],a['source_reference']) != (d['value'],d['rationale'],ref):
            raise ValueError('Broad Clavius reference reading differs: ' + i)
        if (d['value'] == 'unassessed') != (review['items'][i]['value'] == 'unassessed'):
            raise ValueError('Broad Clavius missing evidence differs: ' + i)
        spans = links.get(a['annotation_id'], [])
        if d['value'] != 'yes':
            if spans:
                raise ValueError('Unexpected broad negative/missing evidence: ' + i)
            continue
        if len(spans) != 1:
            raise ValueError('Broad Clavius evidence link missing: ' + i)
        page = next(p for p in data['title_pages'] if p['item_id'] == i)
        text = (root / page['transcription_path']).read_text()
        start, end = ev['start_offset'], ev['end_offset']
        s = spans[0]
        if text[start:end] != ev['wording'] or (s['text'],s['start_offset'],s['end_offset'],s['source_reference']) != (ev['wording'],str(start),str(end),ref):
            raise ValueError('Broad Clavius literal evidence differs: ' + i)
        rel = [r for r in data['item_persons'] if r['item_id'] == i and r['person_id'] in people and r['relationship_type'] == ('author_presenter' if d['subtype'] == 'own_authorship' else 'source_author')]
        if len(rel) != 1 or segments[rel[0]['evidence_segment_id']]['text'] != ev['wording']:
            raise ValueError('Broad Clavius person relationship missing/different: ' + i)
    exported = next(c for c in data['classification_scheme'] if c['category_id'] == REFERENCE_CID)
    assessed = sum(e['reference']['value'] != 'unassessed' for e in review['items'].values())
    if (exported['coverage_items'],exported['coverage_total']) != (str(assessed),str(len(expected))):
        raise ValueError('Broad Clavius coverage denominator differs')
