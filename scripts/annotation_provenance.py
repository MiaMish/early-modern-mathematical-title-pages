"""Describe recorded annotation provenance and coverage, without recoding items."""
import json

REFERENCE = 'scripts/inputs/annotation_provenance_2026-11-23.json'
FIELDS = ('annotation_performed annotated_by annotation_when annotation_model '
          'annotation_reasoning_effort annotation_prompt_status annotation_prompt_reference '
          'annotation_provenance_reference coverage_status coverage_items coverage_total '
          'coverage_scope coverage_basis').split()


def describe(root, tables):
    groups = json.loads((root / REFERENCE).read_text())['groups']
    active = {r['item_id'] for r in tables['annotations']
              if r['category_id'] == 'in_comparison_1482_1705' and r['value'] == 'yes'}
    elements = {r['item_id'] for r in tables['annotations']
                if r['category_id'] == 'in_elements_representatives_1482_1705' and r['value'] == 'yes'}
    extension = set(json.loads((root / 'scripts/inputs/euclid_use_review_2026-11-23.json').read_text())['scope_item_ids'])
    historical = set(json.loads((root / 'scripts/inputs/recovered/euclid_reference_types.json').read_text())) & active
    populated = {}
    for table in ('annotations', 'segments'):
        for row in tables[table]:
            if table == 'annotations' and row['value'] == 'unassessed':
                continue
            populated.setdefault(row['category_id'], set()).add(row['item_id'])
    result = {}
    for category in tables['classification_scheme']:
        cid = category['category_id']
        recorded = populated.get(cid, set())
        scope, scope_label = active, 'Active corpus items, including retained reprints; temporary holds and explicit full-transcription exclusions omitted'
        if cid.startswith('credential_type_'):
            scope = {r['item_id'] for r in tables['annotations'] if r['category_id'] == 'tp_institutional_credential' and r['value'] == 'yes'} & active
            scope_label = '312 active credential-positive items only (137 Elements / 175 other mathematics); retained reprints counted separately; outside-scope absence is not negative'
        elif cid.startswith('euclid_use_'):
            scope, scope_label = extension, '52 active other-mathematical items explicitly naming Euclid; fixed extension scope'
        elif cid in {'tp_adapter_explanatory_role', 'tp_book_coverage_explicit', 'tp_clavius_source_following', 'has_clavius_reference', 'has_commandino_reference', 'adapter_profile_print_extent', 'adapter_person_print_extents'}:
            scope, scope_label = elements, '272 active Elements items only; retained reprints counted separately; temporary holds and explicit full-transcription exclusions omitted'
        elif cid == 'elements_inclusion_basis':
            scope, scope_label = elements, 'Active Elements items'
        elif cid == 'euclid_reference_type':
            scope, scope_label = historical, 'Active retained items in the historical eight-way input; not the whole corpus'
        if not recorded:
            group = 'unpopulated'
        elif cid.startswith('credential_type_'):
            group = 'credential_types'
        elif cid == 'adapter_person_print_extents':
            group = 'adapter_person_geography'
        elif cid == 'adapter_profile_print_extent':
            group = 'adapter_geography'
        elif cid == 'has_commandino_reference':
            group = 'commandino_reference'
        elif cid in {'tp_clavius_source_following', 'has_clavius_reference'}:
            group = 'clavius_following'
        elif cid == 'tp_book_coverage_explicit':
            group = 'book_coverage'
        elif cid == 'tp_ancient_scholar_authority':
            group = 'ancient_authority'
        elif cid == 'tp_adapter_explanatory_role':
            group = 'adapter_explanatory_role'
        elif cid.startswith('tp_'):
            group = 'core'
        elif cid.startswith('euclid_use_'):
            group = 'euclid_use'
        elif cid == 'reviewed_wording':
            group = 'wording'
        elif cid == 'contributor_role_wording':
            group = 'roles'
        elif cid == 'research_inclusion_rationale':
            group = 'inclusion'
        elif cid == 'elements_inclusion_basis':
            group = 'metadata'
        elif category['category_group'] == 'analysis_membership':
            group = 'membership'
        elif category['category_group'] == 'segmentation':
            group = 'extraction'
        else:
            group = 'historical'
        covered = len(recorded & scope)
        status = 'unpopulated' if not recorded else ('full' if scope and covered == len(scope) else 'partial')
        info = groups[group]
        if cid == 'adapter_person_print_extents':
            scope_label += '; coverage counts recorded adapter-to-extent mappings, which can include unassessed individual extents'
        result[cid] = {
            'annotation_performed': 'yes' if recorded else 'not_documented',
            **{f: info[f] for f in FIELDS if f in info},
            'annotation_provenance_reference': REFERENCE + '#/groups/' + group,
            'coverage_status': status,
            'coverage_items': str(covered),
            'coverage_total': str(len(scope)),
            'coverage_scope': scope_label,
            'coverage_basis': ('items with exported literal spans; complete review cannot be inferred'
                               if category['applies_to'] == 'segment' else
                               'items with recorded decisions other than unassessed; uncertainty counts as assessed'),
        }
    return result
