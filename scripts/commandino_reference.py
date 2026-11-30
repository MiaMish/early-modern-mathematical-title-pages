"""Export and validate authored, evidence-backed broad Commandino reference readings."""
import hashlib
import json
from corpus_membership import project_review

CID = 'has_commandino_reference'
SCHEME = 'scripts/inputs/commandino_reference_scheme_2026-11-25.json'
REVIEW = 'scripts/inputs/commandino_reference_review_2026-11-25.json'
METHOD = 'agent_reading_commandino_reference_1'


def load_original(root):
    return tuple(json.loads((root / name).read_text()) for name in [SCHEME, REVIEW])


def load(root):
    scheme, review = load_original(root)
    return scheme, project_review(root, review)


def validate_readings(root, data, scheme, review):
    if len(scheme['categories']) != 1 or scheme['categories'][0]['category_id'] != CID:
        raise ValueError('Expected the broad Commandino reference category')
    if review['scheme_version'] != scheme['version']:
        raise ValueError('Commandino scheme/review versions differ')
    items = {r['item_id']: r for r in data['items']}
    pages = {r['item_id']: r for r in data['title_pages']}
    active = {r['item_id'] for r in data['annotations']
              if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    expected = {i for i in active if items[i]['bibliographic_category'] == 'Elements'}
    if len(expected) != 272 or set(review['items']) != expected or set(review['scope_item_ids']) != expected:
        raise ValueError('Commandino scope differs from 272 active Elements items')
    prior = json.loads((root / 'scripts/inputs/semantic_review.json').read_text())['items']
    for i, e in review['items'].items():
        ev = e['evidence']
        if e['value'] not in scheme['categories'][0]['allowed_values'] or not e['rationale'] or not ev.get('locator'):
            raise ValueError('Invalid Commandino reading: ' + i)
        if e['new_image_inspection'] is not False:
            raise ValueError('This pass must not claim new image inspection: ' + i)
        text = (root / pages[i]['transcription_path']).read_text() if pages[i]['transcription_path'] else ''
        if e['value'] == 'unassessed':
            if text or e['transcription_sha256'] is not None or e['prior_witness'] is not None:
                raise ValueError('Missing-evidence status differs: ' + i)
            if pages[i]['source_comparison_status'] not in {'absent', 'missing_transcription'}:
                raise ValueError('Unassessed record lacks missing-source status: ' + i)
            continue
        if not text or i not in prior or pages[i]['source_comparison_status'] not in {'matched', 'corrected', 'author_verified_text'}:
            raise ValueError('Commandino reading lacks accepted own-item evidence: ' + i)
        digest = hashlib.sha256(text.encode()).hexdigest()
        if e['transcription_sha256'] != digest or prior[i]['transcription_sha256'] != digest or e['prior_witness'] != prior[i]['witness']:
            raise ValueError('Commandino transcription/prior witness differs: ' + i)
        if e['value'] in {'yes', 'uncertain'}:
            start, end = ev.get('start_offset'), ev.get('end_offset')
            if not isinstance(start, int) or not isinstance(end, int) or not 0 <= start < end <= len(text) or text[start:end] != ev['wording']:
                raise ValueError('Commandino literal evidence differs: ' + i)
        if e['value'] == 'yes' and (e['relationship_type'] not in {'source_author', 'author_presenter', 'editor'} or not e['subtype']):
            raise ValueError('Commandino positive lacks relationship/subtype: ' + i)
    return expected


def add_scheme(root, category):
    scheme, _ = load(root)
    e = scheme['categories'][0]
    category(CID, 'named_references', e['label'], e['definition'] + ' Exclusions: ' + e['exclusions'],
             'enum', e['allowed_values'], e['scope'] + ' Agent readings in ' + REVIEW +
             '; name screening followed by candidate-context interpretation; no representative inheritance or fresh image inspection.')


def add_readings(root, tables, annotation, ident, evidence_links, persons):
    scheme, review = load(root)
    validate_readings(root, tables, scheme, review)
    pid = ident('person', 'Federico Commandino')
    if pid not in persons:
        raise ValueError('Existing Federico Commandino identity missing')
    for i, e in review['items'].items():
        ref = REVIEW + '#/items/' + i
        annotation(i, CID, e['value'], METHOD, ref, 'unreviewed' if e['value'] == 'unassessed' else 'reviewed')
        tables['annotations'][-1]['notes'] = e['rationale']
        ev = e['evidence']
        if 'start_offset' not in ev:
            continue
        sid = ident('segment', i, 'commandino-reference-1', ev['start_offset'], ev['end_offset'])
        tables['segments'].append(dict(segment_id=sid, item_id=i, segment_order='', category_id='reviewed_wording',
            text=ev['wording'], start_offset=ev['start_offset'], end_offset=ev['end_offset'], review_status='reviewed',
            source_reference=ref, notes='Broad explicit Commandino reference in accepted own-item title text; exact role and subtype in review input. No fresh image inspection.'))
        evidence_links.add((ident('ann', i, CID), sid))
        if e['value'] == 'yes':
            tables['item_persons'].append(dict(item_id=i, person_id=pid, relationship_type=e['relationship_type'],
                name_as_recorded='Federico Commandino', role_as_recorded=ev['wording'], adapter_profile_id='',
                adapter_profile_label='', evidence_segment_id=sid, source_reference=ref, review_status='reviewed',
                notes=e['subtype'] + ': ' + e['rationale'] + ' Agent interpretation of explicit title attribution; no verified textual genealogy or sole vernacular authorship inferred.'))


def validate(root, data):
    scheme, review = load(root)
    expected = validate_readings(root, data, scheme, review)
    annotations = [a for a in data['annotations'] if a['category_id'] == CID]
    if len(annotations) != len(expected) or {a['item_id'] for a in annotations} != expected:
        raise ValueError('Commandino annotation scope differs')
    segments = {s['segment_id']: s for s in data['segments']}
    links = {}
    for e in data['annotation_evidence']:
        links.setdefault(e['annotation_id'], []).append(segments[e['segment_id']])
    people = {p['person_id'] for p in data['persons'] if p['preferred_name'] == 'Federico Commandino'}
    relations = [r for r in data['item_persons'] if r['source_reference'].startswith(REVIEW + '#/items/')]
    positives = {i for i,e in review['items'].items() if e['value'] == 'yes'}
    if len(relations) != len(positives) or {r['item_id'] for r in relations} != positives:
        raise ValueError('Commandino relationships differ from positive readings')
    for a in annotations:
        i = a['item_id']; e = review['items'][i]; ref = REVIEW + '#/items/' + i
        if (a['value'],a['notes'],a['source_reference'],a['method'],a['review_status']) != (e['value'],e['rationale'],ref,METHOD,'unreviewed' if e['value'] == 'unassessed' else 'reviewed'):
            raise ValueError('Exported Commandino reading differs: ' + i)
        spans = links.get(a['annotation_id'], [])
        if e['value'] not in {'yes', 'uncertain'}:
            if spans:
                raise ValueError('Unexpected Commandino evidence on negative/missing reading: ' + i)
            continue
        ev = e['evidence']
        if len(spans) != 1 or (spans[0]['text'],spans[0]['start_offset'],spans[0]['end_offset'],spans[0]['source_reference']) != (ev['wording'],str(ev['start_offset']),str(ev['end_offset']),ref):
            raise ValueError('Exported Commandino evidence differs: ' + i)
        if e['value'] == 'yes':
            rel = next(r for r in relations if r['item_id'] == i)
            if rel['person_id'] not in people or rel['relationship_type'] != e['relationship_type'] or rel['source_reference'] != ref or rel['role_as_recorded'] != ev['wording'] or segments[rel['evidence_segment_id']]['text'] != ev['wording']:
                raise ValueError('Commandino person-link evidence/identity differs: ' + i)
    category = next(c for c in data['classification_scheme'] if c['category_id'] == CID)
    assessed = sum(e['value'] != 'unassessed' for e in review['items'].values())
    if category['label'] != scheme['categories'][0]['label'] or (category['coverage_items'], category['coverage_total']) != (str(assessed), str(len(expected))):
        raise ValueError('Commandino category/coverage differs')
    return len(expected), len(annotations)
