"""Apply the author's fixed 30 November membership decision to dated reviews.

Original review files remain intact. Only unavailable/unassessed semantic
placeholders are omitted; no positive, negative or uncertain reading is changed.
"""
import json

EXCLUSIONS = 'scripts/inputs/full_transcription_corpus_exclusions_2026-11-30.json'


def excluded_ids(root):
    return set(json.loads((root / EXCLUSIONS).read_text())['item_ids'])


def project_review(root, review):
    excluded = excluded_ids(root)
    for key, entry in review['items'].items():
        if key in excluded and entry.get('value') != 'unassessed':
            raise ValueError('Corpus projection would discard an assessed reading: ' + key)
    return {**review,
            'items': {k: v for k, v in review['items'].items() if k not in excluded},
            'scope_item_ids': [k for k in review['scope_item_ids'] if k not in excluded]}
