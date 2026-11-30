"""Six overlapping types for existing credential-positive active title pages."""
import hashlib
import json

PREFIX = 'credential_type_'
SCHEME = 'scripts/inputs/credential_types_scheme_2026-11-26.json'
REVIEW = 'scripts/inputs/credential_types_review_2026-11-26.json'
METHOD = 'agent_reading_credential_institution_types_1'
COUNTS = {'academic_educational': (62, 139), 'learned_society_academy': (2, 8),
          'religious_ecclesiastical': (63, 124), 'court_household': (14, 56),
          'civic_public_administration': (13, 38), 'military_naval': (5, 13)}


def load(root):
    return [json.loads((root / p).read_text()) for p in (SCHEME, REVIEW)]


def check(root, data, scheme, review):
    items = {r['item_id']: r for r in data['items']}
    pages = {r['item_id']: r for r in data['title_pages']}
    active = {r['item_id'] for r in data['annotations'] if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    positives = {r['item_id'] for r in data['annotations'] if r['category_id'] == 'tp_institutional_credential' and r['value'] == 'yes' and r['item_id'] in active}
    held = set(json.loads((root / 'scripts/inputs/temporary_corpus_hold_2026-11-23.json').read_text())['item_ids'])
    prior = json.loads((root / 'scripts/inputs/semantic_review.json').read_text())['items']
    types = [t['id'] for t in scheme['types']]
    if len(active) != 762 or active & held or len(positives) != 312 or set(review['items']) != positives or set(types) != set(COUNTS):
        raise ValueError('Credential-type population or scheme differs')
    elements = {k for k in positives if items[k]['bibliographic_category'] == 'Elements'}
    if len(elements) != 137:
        raise ValueError('Credential-positive Elements denominator differs')
    if review['scheme_id'] != scheme['scheme_id']:
        raise ValueError('Credential-type scheme ID differs')
    for p, expected in review['release_dependency_sha256'].items():
        if hashlib.sha256((root / p).read_bytes()).hexdigest() != expected:
            raise ValueError('Credential-type dependency changed: ' + p)
    for k, r in review['items'].items():
        if set(r['decisions']) != set(types) or r['original_credential_value'] != 'yes':
            raise ValueError('Incomplete credential-type matrix: ' + k)
        if r['original_credential_evidence'] != prior[k]['decisions']['institutional_credential']['evidence'] or r['prior_witness'] != prior[k]['witness']:
            raise ValueError('Credential-type prior own-item evidence differs: ' + k)
        if r['title_text_path'] != pages[k]['transcription_path']:
            raise ValueError('Credential-type title leaf differs: ' + k)
        path = root / r['title_text_path']
        if hashlib.sha256(path.read_bytes()).hexdigest() != r['title_text_sha256']:
            raise ValueError('Credential-type title text changed: ' + k)
        text = path.read_text()
        yes, uncertain = [], []
        for cat, d in r['decisions'].items():
            if d['value'] not in scheme['values'] or not d.get('rationale'):
                raise ValueError('Invalid credential-type decision: ' + k + '/' + cat)
            if d['value'] != 'no' and not d.get('evidence'):
                raise ValueError('Missing credential-type evidence: ' + k + '/' + cat)
            for ev in d.get('evidence', []):
                if not ev.get('wording'):
                    raise ValueError('Empty credential-type evidence: ' + k)
                if ev['basis'] == 'retained_own_item_title_text':
                    start, end = ev['start_offset'], ev['end_offset']
                    if ev['source_reference'] != r['title_text_path'] or not 0 <= start < end <= len(text) or text[start:end] != ev['wording']:
                        raise ValueError('Credential-type exact span differs: ' + k)
                elif ev['basis'] == 'prior_own_item_credential_reading':
                    if ev['source_reference'] != r['original_credential_reference'] or ev['wording'] != r['original_credential_evidence']['wording']:
                        raise ValueError('Credential-type prior wording differs: ' + k)
                else:
                    raise ValueError('Unsupported credential-type evidence basis: ' + k)
            if d['value'] == 'yes': yes.append(cat)
            if d['value'] == 'uncertain': uncertain.append(cat)
        if yes != r['positive_types'] or uncertain != r['uncertain_types'] or not (yes or uncertain):
            raise ValueError('Credential-type status/lists differ: ' + k)
        status = 'typed_with_uncertainty' if yes and uncertain else 'typed' if yes else 'type_unresolved'
        if r['typing_status'] != status:
            raise ValueError('Credential-type resolution status differs: ' + k)
    for cat, (e, all_items) in COUNTS.items():
        if sum(review['items'][k]['decisions'][cat]['value'] == 'yes' for k in elements) != e or sum(r['decisions'][cat]['value'] == 'yes' for r in review['items'].values()) != all_items:
            raise ValueError('Credential-type positive count differs: ' + cat)
    if sum(d['value'] == 'uncertain' for r in review['items'].values() for d in r['decisions'].values()) != 8:
        raise ValueError('Credential-type uncertainty count differs')
    return positives


def add_scheme(root, category):
    scheme, _ = load(root)
    for t in scheme['types']:
        category(PREFIX + t['id'], 'source_reviewed', t['label'], t['definition'], 'enum', scheme['values'],
                 'Scoped to 312 active tp_institutional_credential=yes items only (137 Elements / 175 other mathematics). Overlapping types; outside-scope absence is not no. Agent item-specific readings, author item review pending. Rules: ' + SCHEME + '; evidence: ' + REVIEW)


def spans(root, reading, decision):
    """Align retained literal evidence; never invent coordinates for image wording."""
    text = (root / reading['title_text_path']).read_text()
    result = set()
    for ev in decision.get('evidence', []):
        quote = ev['wording']
        if ev['basis'] == 'retained_own_item_title_text':
            start, end = ev['start_offset'], ev['end_offset']
        else:
            old = reading['original_credential_evidence']
            start, end = old.get('start_offset'), old.get('end_offset')
            if not isinstance(start, int) or not isinstance(end, int) or text[start:end] != quote:
                start = text.find(quote)
                if start < 0 or text.find(quote, start + 1) >= 0:
                    continue
                end = start + len(quote)
        if text[start:end] != quote:
            raise ValueError('Credential-type export alignment differs')
        result.add((start, end, quote))
    return sorted(result)


def add_readings(root, tables, annotation, ident, evidence_links):
    scheme, review = load(root)
    check(root, tables, scheme, review)
    for k, r in sorted(review['items'].items()):
        for cat, d in r['decisions'].items():
            cid = PREFIX + cat
            ref = REVIEW + '#/items/' + k + '/decisions/' + cat
            annotation(k, cid, d['value'], METHOD, ref, 'reviewed')
            tables['annotations'][-1]['notes'] = d['rationale'] + ' Agent item-level interpretation; author review pending.'
            for start, end, quote in spans(root, r, d):
                sid = ident('segment', k, 'credential-types-1', cid, start, end)
                tables['segments'].append(dict(segment_id=sid, item_id=k, segment_order='',
                    category_id='reviewed_wording', text=quote, start_offset=start, end_offset=end,
                    review_status='reviewed', source_reference=ref,
                    notes='Credential-type interpretation of retained own-item wording. Original evidence basis and prior witness preserved in review input; no new image inspection. Unaligned prior image-only wording remains in that input without fabricated offsets.'))
                evidence_links.add((ident('ann', k, cid), sid))


def validate(root, data):
    scheme, review = load(root)
    expected = check(root, data, scheme, review)
    exported = {(a['item_id'], a['category_id']): a for a in data['annotations'] if a['category_id'].startswith(PREFIX)}
    if len(exported) != 1872 or set(exported) != {(k, PREFIX + cat) for k in expected for cat in COUNTS}:
        raise ValueError('Credential-type annotation scope differs')
    segments = {s['segment_id']: s for s in data['segments']}
    links = {}
    for link in data['annotation_evidence']:
        links.setdefault(link['annotation_id'], []).append(segments[link['segment_id']])
    for (k, cid), a in exported.items():
        cat = cid.removeprefix(PREFIX); d = review['items'][k]['decisions'][cat]
        ref = REVIEW + '#/items/' + k + '/decisions/' + cat
        if (a['value'], a['method'], a['source_reference'], a['review_status'], a['notes']) != (d['value'], METHOD, ref, 'reviewed', d['rationale'] + ' Agent item-level interpretation; author review pending.'):
            raise ValueError('Credential-type export differs from authored reading: ' + k)
        actual = links.get(a['annotation_id'], [])
        if any(s['source_reference'] != ref or s['category_id'] != 'reviewed_wording' for s in actual):
            raise ValueError('Credential-type evidence reference differs: ' + k)
        if sorted((int(s['start_offset']), int(s['end_offset']), s['text']) for s in actual) != spans(root, review['items'][k], d):
            raise ValueError('Credential-type exported evidence differs: ' + k)
    categories = [c for c in data['classification_scheme'] if c['category_id'].startswith(PREFIX)]
    if len(categories) != 6 or any((c['coverage_items'], c['coverage_total'], c['coverage_status']) != ('312', '312', 'full') for c in categories):
        raise ValueError('Credential-type scoped coverage differs')
    return len(expected), len(exported)
