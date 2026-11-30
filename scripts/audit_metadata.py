#!/usr/bin/env python3
"""Inventory metadata gaps and candidate relationships without changing identities."""
import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / 'data' / (name + '.csv')).open(newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def normalize(value):
    return re.sub(r'\W+', ' ', unicodedata.normalize('NFKC', value).casefold()).strip()


def main():
    items = rows('items')
    people = rows('item_persons')
    places = rows('item_places')
    tps = {r['item_id']: r for r in rows('title_pages')}
    snapshot = json.loads((ROOT / 'scripts/inputs/research_inputs.json').read_text())
    annotations = rows('annotations')
    buckets = defaultdict(list)
    for item in items:
        original = snapshot['items'][item['item_id']]
        # This is deliberately only a candidate search: multiple same-year works
        # by one author in one city must not be merged by a metadata fingerprint.
        if original['author_or_editor'] and original['city']:
            buckets[(normalize(original['author_or_editor']), item['year_start'], normalize(original['city']))].append(item['item_id'])
    candidates = [dict(author_year_city=list(key), item_ids=members, status='candidate_only; distinct works/printings possible')
                  for key, members in sorted(buckets.items()) if len(members) > 1]
    keys = {r['item_id']: r for r in items}
    relationships = [dict(item_id=r['item_id'], related_item_id=r['suspected_reprint_of'], issue='suspected relationship violates date/direction rule')
                     for r in items if r['suspected_reprint_of'] and (keys[r['suspected_reprint_of']]['year_start'] > r['year_start'] or keys[r['suspected_reprint_of']]['suspected_reprint_of'] == r['item_id'])]
    titled = lambda k: bool(keys[k]['short_title'] or tps[k]['transcription_path'])
    comparisons = json.loads((ROOT / 'scripts/inputs/source_comparison.json').read_text())['items']
    image_groups = defaultdict(list)
    for key in keys:
        review = comparisons[key]
        if review['status'] in {'matched', 'corrected'} and review.get('image_sha256'):
            original = snapshot['items'][key]
            image_groups[(review['image_sha256'], original['year'], original['city'])].append(key)
    report = {
        'population': {'items': len(items), 'unit': 'current retained bibliographic item; not deduplicated publications'},
        'method': 'CSV-derived audit only. Empty optional fields are unknown, not errors. Candidate groups and literal person labels are not authority identifications or grounds for automatic merges.',
        'missing_fields': {field: [r['item_id'] for r in items if not r[field]] for field in ['short_title', 'year_start', 'languages', 'format']},
        'no_short_title_or_usable_transcription': [r['item_id'] for r in items if not titled(r['item_id'])],
        'elements_unknown_book_coverage': [r['item_id'] for r in items if r['bibliographic_category'] == 'Elements' and not r['elements_books']],
        'inclusion_basis': {'catalogue_tag_count': sum(r['category_id'] == 'elements_inclusion_basis' for r in annotations),
                            'source_backed_rationale_count': sum(r['category_id'] == 'research_inclusion_rationale' for r in annotations),
                            'items_with_any_inclusion_basis': len({r['item_id'] for r in annotations if r['category_id'] in {'elements_inclusion_basis', 'research_inclusion_rationale'}}),
                            'remaining_meaning': 'Frozen population membership is provenance, not a completed source-based inclusion rationale. Absence of a catalogue tag is not absence from Euclid in print. Catalogue-subject and visual rationales have separate methods and scopes.'},
        'author_year_city_candidate_groups': candidates,
        'examined_duplicate_candidate': {'item_ids': ['F2WVY3', 'Oxford_1705'],
            'evidence': 'Both Scarburgh, Oxford Theater 1705; full title and inspected Wellcome witness agree. F2WVY3 local image and Oxford scan leaf 7 show matching handwritten number 86895.',
            'source_reference': 'scripts/inputs/source_comparison.json#/items/Oxford_1705/witness',
            'membership': {k: [a['category_id'] for a in annotations if a['item_id'] == k and a['category_id'].startswith('in_') and a['value'] == 'yes'] for k in ['F2WVY3', 'Oxford_1705']},
            'decision': 'Author approved merge into Oxford_1705 on 21 November 2026; F2WVY3 retained in scripts/inputs/item_merges.json. Historical inputs unchanged; geography denominator reduced by one.'},
        'same_image_year_place_candidates': [{'item_ids': members, 'image_sha256': group[0], 'status': 'needs bibliographic identity review; image reuse alone does not establish duplicate records'} for group, members in image_groups.items() if len(members) > 1],
        'relationship_direction_flags': relationships,
        'people': {'literal_person_records': len(rows('persons')), 'associations': len(people), 'review_status': dict(Counter(r['review_status'] for r in people)),
                   'qualified_name_labels': sorted({r['name_as_recorded'] for r in people if '?' in r['name_as_recorded']}),
                   'policy': 'Do not infer same-person identity or a lineage from splitting joint names or repeating a metadata label. Unreviewed adapter-profile strings remain explicitly provisional.'},
        'places': {'literal_place_records': len(rows('places')), 'associations': len(places),
                   'policy': 'No regional classifications are currently published; no inferred modern or historical region scheme added.'},
    }
    destination = ROOT / 'validation/metadata_audit.json'
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'missing_counts': {k: len(v) for k, v in report['missing_fields'].items()}, 'candidate_groups': len(candidates),
                      'title_and_transcription_missing': len(report['no_short_title_or_usable_transcription']), 'direction_flags': len(relationships)}))


if __name__ == '__main__':
    main()
