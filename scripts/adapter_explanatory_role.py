"""Export authored full-transcription readings; never classify from wording."""
import hashlib
import json
from corpus_membership import project_review

CID = 'tp_adapter_explanatory_role'
SCHEME = 'scripts/inputs/adapter_explanatory_role_scheme_2026-11-29.json'
REVIEW = 'scripts/inputs/adapter_explanatory_role_review_2026-11-29.json'
METHOD = 'agent_full_transcription_adapter_explanatory_role_1'


def load_original(root):
    return json.loads((root / SCHEME).read_text()), json.loads((root / REVIEW).read_text())


def load(root):
    scheme, review = load_original(root)
    return scheme, project_review(root, review)


def validate_readings(root, data, scheme, review):
    if scheme['category_id'] != CID or review['scheme_version'] != scheme['version']:
        raise ValueError('Explanatory-role scheme/version differs')
    items = {r['item_id']: r for r in data['items']}
    pages = {r['item_id']: r for r in data['title_pages']}
    active = {a['item_id'] for a in data['annotations']
              if a['category_id'] == 'in_comparison_1482_1705' and a['value'] == 'yes'}
    expected = {i for i in active if items[i]['bibliographic_category'] == 'Elements'}
    if len(expected) != 272 or set(review['items']) != expected or set(review['scope_item_ids']) != expected or len(review['scope_item_ids']) != 272:
        raise ValueError('Explanatory-role scope differs from 272 active Elements items')
    prior = json.loads((root / 'scripts/inputs/semantic_review.json').read_text())['items']
    for name, digest in review['input_sha256'].items():
        if not name.startswith('dataset/') or hashlib.sha256((root / name.removeprefix('dataset/')).read_bytes()).hexdigest() != digest:
            raise ValueError('Explanatory-role input changed: ' + name)
    for i, e in review['items'].items():
        if e['value'] not in scheme['allowed_values'] or not e['rationale'] or e['new_image_inspection'] is not False:
            raise ValueError('Invalid explanatory-role reading: ' + i)
        path = pages[i]['transcription_path']
        if e['transcription_path'] != path:
            raise ValueError('Explanatory-role path differs: ' + i)
        if not path:
            if (e['value'] != 'unassessed' or e['transcription_sha256'] is not None or e['prior_witness'] is not None
                    or e['evidence'] or e['assessment_basis'] != 'unavailable_transcription'
                    or any(e[k] for k in ['credited_explanatory_contributor', 'expression_type', 'explanation_target'])):
                raise ValueError('Unavailable transcription carries a reading: ' + i)
            if pages[i]['source_comparison_status'] not in {'absent', 'missing_transcription'}:
                raise ValueError('Missing source status differs: ' + i)
            continue
        if (i not in prior or pages[i]['source_comparison_status'] not in {'matched', 'corrected', 'author_verified_text'}
                or e['value'] == 'unassessed' or e['assessment_basis'] != 'full_transcription_semantic_reading'):
            raise ValueError('Reading lacks accepted full-transcription basis: ' + i)
        text = (root / path).read_text()
        digest = hashlib.sha256(text.encode()).hexdigest()
        if digest != e['transcription_sha256'] or digest != prior[i]['transcription_sha256'] or e['prior_witness'] != prior[i]['witness']:
            raise ValueError('Explanatory-role source/witness differs: ' + i)
        if e['value'] in {'yes', 'uncertain'}:
            if (not e['evidence'] or not e['credited_explanatory_contributor']
                    or e['expression_type'] not in scheme['expression_types']
                    or e['explanation_target'] not in scheme['explanation_targets']):
                raise ValueError('Missing explanatory relationship/evidence: ' + i)
            for ev in e['evidence']:
                start, end = ev['start_offset'], ev['end_offset']
                if (type(start) is not int or type(end) is not int or not 0 <= start < end <= len(text)
                        or text[start:end] != ev['wording'] or ev['source_reference'] != path):
                    raise ValueError('Explanatory-role literal evidence differs: ' + i)
        elif e['evidence'] or any(e[k] for k in ['credited_explanatory_contributor', 'expression_type', 'explanation_target']):
            raise ValueError('Negative explanatory-role reading carries positive relationship: ' + i)
    return expected


def add_scheme(root, category):
    scheme, _ = load(root)
    category(CID, 'source_reviewed', scheme['label'], scheme['definition'] + ' Exclusions: ' + scheme['exclusions'],
             'enum', scheme['allowed_values'], scheme['scope'] + ' Rules: ' + SCHEME + '; readings: ' + REVIEW +
             '. Outside-scope absence is not no. Agent item interpretations await author review; original core preserved.')


def add_readings(root, tables, annotation, ident, evidence_links):
    scheme, review = load(root)
    validate_readings(root, tables, scheme, review)
    for i, e in sorted(review['items'].items()):
        ref = REVIEW + '#/items/' + i
        annotation(i, CID, e['value'], METHOD, ref, 'unreviewed' if e['value'] == 'unassessed' else 'reviewed')
        tables['annotations'][-1]['notes'] = e['rationale']
        for ev in e['evidence']:
            sid = ident('segment', i, scheme['version'], ev['start_offset'], ev['end_offset'])
            tables['segments'].append(dict(segment_id=sid, item_id=i, segment_order='', category_id='reviewed_wording',
                text=ev['wording'], start_offset=ev['start_offset'], end_offset=ev['end_offset'],
                review_status='reviewed', source_reference=ref,
                notes='Full-transcription agent interpretation of the adapter’s advertised explanatory role; contributor, target, expression, rationale and prior witness in the extension input. No new image inspection.'))
            evidence_links.add((ident('ann', i, CID), sid))


def validate(root, data):
    scheme, review = load(root)
    expected = validate_readings(root, data, scheme, review)
    exported = [a for a in data['annotations'] if a['category_id'] == CID]
    if len(exported) != len(expected) or {a['item_id'] for a in exported} != expected:
        raise ValueError('Incomplete or out-of-scope explanatory-role export')
    cats = [c for c in data['classification_scheme'] if c['category_id'] == CID]
    assessed = sum(e['value'] != 'unassessed' for e in review['items'].values())
    if (len(cats) != 1 or cats[0]['label'] != scheme['label']
            or cats[0]['definition'] != scheme['definition'] + ' Exclusions: ' + scheme['exclusions']
            or json.loads(cats[0]['allowed_values']) != scheme['allowed_values']
            or (cats[0]['coverage_items'], cats[0]['coverage_total']) != (str(assessed), str(len(expected)))):
        raise ValueError('Explanatory-role exported schema/coverage differs')
    segments = {s['segment_id']: s for s in data['segments']}
    links = {}
    for link in data['annotation_evidence']:
        links.setdefault(link['annotation_id'], []).append(segments[link['segment_id']])
    for a in exported:
        i = a['item_id']; e = review['items'][i]; ref = REVIEW + '#/items/' + i
        if (a['value'], a['notes'], a['source_reference'], a['method'], a['review_status']) != (
                e['value'], e['rationale'], ref, METHOD, 'unreviewed' if e['value'] == 'unassessed' else 'reviewed'):
            raise ValueError('Explanatory-role annotation differs: ' + i)
        actual = sorted((s['text'], int(s['start_offset']), int(s['end_offset']), s['source_reference'], s['category_id'], s['review_status']) for s in links.get(a['annotation_id'], []))
        wanted = sorted((v['wording'], v['start_offset'], v['end_offset'], ref, 'reviewed_wording', 'reviewed') for v in e['evidence'])
        if actual != wanted:
            raise ValueError('Explanatory-role exported evidence differs: ' + i)
    return len(expected), len(exported)
