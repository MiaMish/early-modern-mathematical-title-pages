"""Separate recorded-adapter geography, pooling joint profiles without identity merges."""
import hashlib
import json
from corpus_membership import EXCLUSIONS
from collections import defaultdict
from adapter_geography import calculate as profile_calculation

CID = 'adapter_person_print_extents'
SCHEME = 'scripts/inputs/adapter_person_geography_scheme_2026-11-26.json'
REVIEW = 'scripts/inputs/adapter_person_geography_review_2026-11-26.json'
METHOD = 'metadata_derived_adapter_person_geography_1'


def load(root):
    scheme, review = [json.loads((root / p).read_text()) for p in [SCHEME, REVIEW]]
    regional_path = root / scheme['regional_scheme']
    if hashlib.sha256(regional_path.read_bytes()).hexdigest() != review['regional_scheme_sha256']:
        raise ValueError('Per-adapter regional scheme changed')
    return scheme, review, json.loads(regional_path.read_text())


def calculate(data, scheme, regional, scope_item_ids=None):
    if scheme['category_id'] != CID:
        raise ValueError('Unexpected per-adapter geography category')
    expected = set(profile_calculation(data, regional, scope_item_ids)['scope_item_ids'])
    people = {r['person_id']: r for r in data['persons']}
    mapping = {r['place_id']: r['region_id'] for r in regional['place_regions']}
    places = defaultdict(set)
    for r in data['item_places']:
        if r['relationship_type'] == 'printing_place' and r['item_id'] in expected:
            places[r['item_id']].add(r['place_id'])
    groups, profile_ids = defaultdict(set), defaultdict(set)
    for r in data['item_persons']:
        if r['item_id'] in expected and r['relationship_type'] == 'adapter':
            if r['person_id'] not in people:
                raise ValueError('Adapter identity is absent')
            groups[r['person_id']].add(r['item_id'])
            profile_ids[r['person_id']].add(r['adapter_profile_id'])
    if set().union(*groups.values()) != expected:
        raise ValueError('Per-adapter analysis expects adapter coverage of all scoped items')
    results = {}
    assignments = {i: {} for i in sorted(expected)}
    for p, ids in sorted(groups.items()):
        cs = set().union(*(places[i] for i in ids)); rs = {mapping[c] for c in cs}
        missing = sorted(i for i in ids if not places[i])
        value = 'unassessed' if missing else 'single_city' if len(cs) == 1 else 'single_region' if len(rs) == 1 else 'two_regions' if len(rs) == 2 else 'three_plus_regions'
        identity_kind = 'unidentified_group' if people[p]['preferred_name'] == 'Unidentified adapter (Basel Boethius 1546/1570)' else 'recorded_name'
        results[p] = dict(person_id=p, name=people[p]['preferred_name'], identity_kind=identity_kind,
                          item_ids=sorted(ids), joint_profile_ids=sorted(profile_ids[p]), place_ids=sorted(cs),
                          region_ids=sorted(rs), missing_place_item_ids=missing, value=value)
        for i in ids:
            assignments[i][p] = value
    assignments = {i: dict(sorted(v.items())) for i,v in assignments.items()}
    return {'scope_item_ids': sorted(expected), 'adapters': results, 'items': assignments}


def check_review(data, scheme, review, regional):
    if scheme['version'] != review['scheme_version']:
        raise ValueError('Per-adapter scheme/review versions differ')
    historical = calculate(data, scheme, regional, review['scope_item_ids'])
    for key in ['scope_item_ids', 'adapters', 'items']:
        if historical[key] != review[key]:
            raise ValueError('Per-adapter authored inventory differs: ' + key)
    return calculate(data, scheme, regional)


def add_scheme(root, category):
    s, _, _ = load(root)
    category(CID, 'bibliographic_geography', s['label'], s['definition'], 'text', [],
             s['scope'] + ' Canonical JSON person_id-to-extent object per item. Pool only adapter links across joint profiles. ' +
             'Unknown full extents are encoded as unassessed within the mapping; overlapping item links are intentional. Rules in ' + SCHEME + '; historical inventory in ' + REVIEW + '; current membership recalculation under ' + EXCLUSIONS)


def add_readings(root, tables, annotation):
    s,r,regional = load(root)
    result = check_review(tables,s,r,regional)
    for i, mapping in result['items'].items():
        annotation(i, CID, json.dumps(mapping,ensure_ascii=False,sort_keys=True), METHOD, EXCLUSIONS + '#/extension_policy', 'reviewed')
        tables['annotations'][-1]['notes'] = 'Per-adapter full-extent mapping, pooling all joint profiles. One item may contribute to several adapters and extent rows. A mapping value unassessed means missing place coverage, not an unknown location for every associated item.'


def validate(root, data):
    s,r,regional = load(root)
    result = check_review(data,s,r,regional)
    annotations = [a for a in data['annotations'] if a['category_id'] == CID]
    if len(annotations) != len(result['items']) or {a['item_id'] for a in annotations} != set(result['items']):
        raise ValueError('Per-adapter annotation scope differs')
    for a in annotations:
        i = a['item_id']
        if a['value'] != json.dumps(result['items'][i],ensure_ascii=False,sort_keys=True) or (a['method'],a['source_reference'],a['review_status']) != (METHOD,EXCLUSIONS + '#/extension_policy','reviewed'):
            raise ValueError('Per-adapter export differs: ' + i)
    c = next(c for c in data['classification_scheme'] if c['category_id'] == CID)
    if c['label'] != s['label'] or (c['coverage_items'],c['coverage_total']) != ('272','272'):
        raise ValueError('Per-adapter mapping coverage differs')
    ids = {a['annotation_id'] for a in annotations}
    if any(e['annotation_id'] in ids for e in data['annotation_evidence']):
        raise ValueError('Metadata-derived per-adapter map must not claim textual evidence')
    return len(result['adapters']),len(annotations)
