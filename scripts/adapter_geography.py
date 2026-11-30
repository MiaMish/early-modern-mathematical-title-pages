"""Reproduce the authored, fixed-region adapter-profile metadata classification."""
import json
from corpus_membership import EXCLUSIONS
from collections import defaultdict

CID = 'adapter_profile_print_extent'
SCHEME = 'scripts/inputs/adapter_geography_scheme_2026-11-26.json'
REVIEW = 'scripts/inputs/adapter_geography_review_2026-11-26.json'
METHOD = 'metadata_derived_adapter_profile_geography_1'


def load(root):
    return tuple(json.loads((root / p).read_text()) for p in [SCHEME, REVIEW])


def calculate(data, scheme, scope_item_ids=None):
    if scheme['category_id'] != CID or set(scheme['allowed_values']) != {'single_city', 'single_region', 'two_regions', 'three_plus_regions', 'unassessed'}:
        raise ValueError('Adapter geography scheme differs')
    items = {r['item_id']: r for r in data['items']}
    active = {r['item_id'] for r in data['annotations'] if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    expected = (set(scope_item_ids) if scope_item_ids is not None else
                {i for i in active if items[i]['bibliographic_category'] == 'Elements'})
    if len(expected) != (278 if scope_item_ids is not None else 272):
        raise ValueError('Adapter geography population differs from recorded scope')
    names = {r['place_id']: r['preferred_name'] for r in data['places']}
    places = defaultdict(set)
    for r in data['item_places']:
        if r['relationship_type'] == 'printing_place' and r['item_id'] in expected:
            if r['place_id'] not in names:
                raise ValueError('Unknown printing place')
            places[r['item_id']].add(r['place_id'])
    regions = {r['region_id']: r for r in scheme['regions']}
    if len(regions) != len(scheme['regions']):
        raise ValueError('Duplicate study region')
    mapping = {}
    for r in scheme['place_regions']:
        pid = r['place_id']
        if pid in mapping or names.get(pid) != r['place_name'] or r['region_id'] not in regions or not r['rationale']:
            raise ValueError('Invalid/ambiguous place-region mapping: ' + pid)
        mapping[pid] = r['region_id']
    active_places = set().union(*(places[i] for i in expected))
    if not active_places <= set(mapping):
        raise ValueError('Place-region map must cover active Elements places')
    profile_items, item_profiles = defaultdict(set), defaultdict(set)
    labels = {}
    for r in data['item_persons']:
        i, p = r['item_id'], r['adapter_profile_id']
        if i not in expected or r['relationship_type'] != 'adapter' or not p:
            continue
        if not r['adapter_profile_label'] or (p in labels and labels[p] != r['adapter_profile_label']):
            raise ValueError('Profile label missing or inconsistent: ' + p)
        labels[p] = r['adapter_profile_label']
        profile_items[p].add(i); item_profiles[i].add(p)
    if any(len(v) != 1 for v in item_profiles.values()):
        raise ValueError('An item has multiple distinct adapter profiles; counts would overlap')
    profiles = {}
    for p, ids in sorted(profile_items.items()):
        cities = set().union(*(places[i] for i in ids))
        missing = sorted(i for i in ids if not places[i])
        rs = {mapping[c] for c in cities}
        value = ('unassessed' if missing or not cities else 'single_city' if len(cities) == 1 else
                 'single_region' if len(rs) == 1 else 'two_regions' if len(rs) == 2 else 'three_plus_regions')
        profiles[p] = dict(profile_id=p, profile_label=labels[p], item_ids=sorted(ids),
                           place_ids=sorted(cities), region_ids=sorted(rs), missing_place_item_ids=missing, value=value)
    assignments = {}
    for i in sorted(expected):
        p = next(iter(item_profiles[i])) if item_profiles[i] else ''
        value = profiles[p]['value'] if p else 'unassessed'
        reason = ('No imported adapter profile; retained in the active item denominator.' if not p else
                  'Profile has an item with missing printing-place metadata; geographical extent unassessed.' if value == 'unassessed' else
                  'Complete literal adapter profile spans ' + str(len(profiles[p]['place_ids'])) + ' distinct printing places and ' + str(len(profiles[p]['region_ids'])) + ' fixed study regions across its active Elements items. Joint profiles remain joint.')
        assignments[i] = dict(profile_id=p, value=value, rationale=reason)
    return {'scope_item_ids': sorted(expected), 'profiles': profiles, 'items': assignments}


def check_review(data, scheme, review):
    if scheme['version'] != review['scheme_version']:
        raise ValueError('Adapter geography scheme/review versions differ')
    historical = calculate(data, scheme, review['scope_item_ids'])
    for key in ['scope_item_ids', 'profiles', 'items']:
        if review[key] != historical[key]:
            raise ValueError('Authored adapter geography ' + key + ' differ from metadata/rules')
    return calculate(data, scheme)


def add_scheme(root, category):
    scheme, _ = load(root)
    category(CID, 'bibliographic_geography', scheme['label'], scheme['definition'], 'enum', scheme['allowed_values'],
             scheme['scope'] + ' Rules and fixed place-region mappings in ' + SCHEME +
             '; historical inventory in ' + REVIEW + '; current membership recalculation under ' + EXCLUSIONS + '. Missing adapter/place metadata is unassessed. No title-page or dated-sovereignty inference.')


def add_readings(root, tables, annotation):
    scheme, review = load(root)
    result = check_review(tables, scheme, review)
    for i, e in result['items'].items():
        ref = EXCLUSIONS + '#/extension_policy'
        annotation(i, CID, e['value'], METHOD, ref, 'unreviewed' if e['value'] == 'unassessed' else 'reviewed')
        tables['annotations'][-1]['notes'] = e['rationale']


def validate_author_assignments(root, data):
    path = 'scripts/inputs/adapter_profile_decisions_2026-11-26.json'
    decisions = json.loads((root / path).read_text())
    from build_dataset import ident
    import re
    for i, e in decisions['items'].items():
        label = e['profile_label']
        rows = [r for r in data['item_persons'] if r['item_id'] == i and r['relationship_type'] == 'adapter']
        names = {n.strip() for n in re.split(r'\s*(?:,|;|\band\b|\bet\b|&)\s*', label) if n.strip()}
        if len(rows) != len(names) or {r['name_as_recorded'] for r in rows} != names:
            raise ValueError('Author adapter names differ: ' + i)
        for r in rows:
            if (r['adapter_profile_label'], r['adapter_profile_id'], r['source_reference'], r['review_status']) != (label, ident('profile', label), path + '#/items/' + i, 'reviewed'):
                raise ValueError('Author adapter profile/provenance differs: ' + i)
    item = next(r for r in data['items'] if r['item_id'] == 's.l_1650')
    if any(item[k] != v for k,v in decisions['s_l_1650_protected_metadata'].items()):
        raise ValueError('s.l_1650 metadata other than adapter/provenance was changed')
    if any(r['item_id'] == 's.l_1650' for r in data['item_places']):
        raise ValueError('s.l_1650 must retain unknown printing place')
    page = next(r for r in data['title_pages'] if r['item_id'] == 's.l_1650')
    if page != decisions['s_l_1650_protected_title_page']:
        raise ValueError('s.l_1650 must not inherit title-page evidence')


def validate(root, data):
    scheme, review = load(root)
    result = check_review(data, scheme, review)
    validate_author_assignments(root, data)
    annotations = [r for r in data['annotations'] if r['category_id'] == CID]
    if len(annotations) != len(result['items']) or {a['item_id'] for a in annotations} != set(result['items']):
        raise ValueError('Adapter geography annotations differ from active scope')
    for a in annotations:
        e = result['items'][a['item_id']]
        if (a['value'], a['notes'], a['method'], a['source_reference'], a['review_status']) != (
                e['value'], e['rationale'], METHOD, EXCLUSIONS + '#/extension_policy',
                'unreviewed' if e['value'] == 'unassessed' else 'reviewed'):
            raise ValueError('Adapter geography export differs: ' + a['item_id'])
    category = next(c for c in data['classification_scheme'] if c['category_id'] == CID)
    assessed = sum(e['value'] != 'unassessed' for e in result['items'].values())
    if category['category_group'] != 'bibliographic_geography' or category['label'] != scheme['label'] or (category['coverage_items'], category['coverage_total']) != (str(assessed), str(len(result['items']))):
        raise ValueError('Adapter geography category/coverage differs')
    annotation_ids = {a['annotation_id'] for a in annotations}
    if any(e['annotation_id'] in annotation_ids for e in data['annotation_evidence']):
        raise ValueError('Metadata-derived geography must not claim title-page wording evidence')
    return len(result['profiles']), len(annotations)
