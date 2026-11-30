"""Schemas for the companion dataset. Python standard library only."""

TABLES = {
    "items": "item_id short_title year_start year_end ustc_id bibliographic_category format languages elements_books suspected_reprint_of notes",
    "title_pages": "item_id title_page_status source_comparison_status holding_institution shelfmark source_url facsimile_url image_path transcription_path transcription_source transcription_method image_examined has_illustration image_rights_statement image_rights_url image_redistribution_status rights_basis rights_checked_date transcription_rights_statement notes",
    "title_page_sources": "source_id item_id source_url facsimile_url shelfmark volume source_image_filename image_rights_statement image_rights_url image_redistribution_status rights_basis rights_checked_date notes",
    "segments": "segment_id item_id segment_order category_id text start_offset end_offset review_status source_reference notes",
    "annotations": "annotation_id item_id category_id value method source_reference review_status notes",
    "annotation_evidence": "annotation_id segment_id",
    "classification_scheme": "category_id category_group annotation_performed annotated_by annotation_when annotation_model annotation_reasoning_effort annotation_prompt_status annotation_prompt_reference annotation_provenance_reference coverage_status coverage_items coverage_total coverage_scope coverage_basis label definition applies_to value_type allowed_values decision_rule",
    "persons": "person_id preferred_name identification_note",
    "item_persons": "item_id person_id relationship_type name_as_recorded role_as_recorded adapter_profile_id adapter_profile_label evidence_segment_id source_reference review_status notes",
    "places": "place_id preferred_name identification_note",
    "item_places": "item_id place_id relationship_type place_as_recorded source_reference notes",
}
TABLES = {name: columns.split() for name, columns in TABLES.items()}

PRIMARY = {
    "items": ["item_id"], "title_pages": ["item_id"],
    "title_page_sources": ["source_id"], "segments": ["segment_id"],
    "annotations": ["annotation_id"], "classification_scheme": ["category_id"],
    "persons": ["person_id"], "places": ["place_id"],
    "annotation_evidence": ["annotation_id", "segment_id"],
    "item_persons": ["item_id", "person_id", "relationship_type"],
    "item_places": ["item_id", "place_id", "relationship_type"],
}

FOREIGN = {}
for table, columns in TABLES.items():
    links = []
    for field, resource, key in [
        ("item_id", "items", "item_id"), ("suspected_reprint_of", "items", "item_id"),
        ("category_id", "classification_scheme", "category_id"),
        ("person_id", "persons", "person_id"), ("place_id", "places", "place_id"),
        ("annotation_id", "annotations", "annotation_id"),
        ("segment_id", "segments", "segment_id"),
        ("evidence_segment_id", "segments", "segment_id"),
    ]:
        if field in columns and not (table == resource and field != "suspected_reprint_of"):
            links.append({"fields": [field], "reference": {"resource": resource, "fields": [key]}})
    FOREIGN[table] = links

DESCRIPTIONS = {
    "items": "Included bibliographic items; item is a neutral research unit.",
    "title_pages": "One title-page record per item; selected image and transcription access.",
    "title_page_sources": "All retained source-copy references and their individual image rights.",
    "segments": "Selected extracted textual features, not a reconstructed reading sequence.",
    "annotations": "Historical interpretations, explicitly source-reviewed tp_ decisions, documented inclusion rationales, bibliographic geography, and analysis memberships; method and review_status distinguish their evidence.",
    "annotation_evidence": "Historical lexical-trigger links and direct wording links for source-reviewed tp_ decisions. Methods and category namespaces distinguish computational triggers from semantic readings.",
    "classification_scheme": "Segmentation, semantic, historical, bibliographic-geography and analysis-membership definitions.",
    "persons": "Literal bibliographic name identities and explicitly labelled anonymous grouping placeholders; authority disambiguation is incomplete.",
    "item_persons": "Bibliographic person relationships and literal adapter-profile groupings.",
    "places": "Distinct printing-place labels from frozen metadata.",
    "item_places": "Printing places attributed to items in frozen metadata.",
}

FIELD_NOTES = {
    "source_comparison_status": "matched/corrected: visual title identity and available-imprint comparison, not a full diplomatic proofread or proof of original physical-copy provenance; conflicting: unresolved work/printing/page/text discrepancy, withheld from title-page analysis; author_verified_text: EiP text verified by the author without a local image inspection; no_local_image: imported text remains unverified; missing_transcription: no usable text; absent: established no separate title page. Details and inspected image hashes are in scripts/inputs/source_comparison.json.",
    "title_page_status": "printed or handwritten_substitute where established by source inspection/author decision; absent for an established missing title page; unverified otherwise. Unavailable text does not establish absence.",
    "item_id": "Stable item key, preserved verbatim from the research inputs.",
    "short_title": "Identifying title from frozen metadata or an explicit source-based correction in scripts/inputs/metadata_corrections.json; empty where still unknown.",
    "year_start": "First publication year, with explicitly documented author-selected single-year decisions applied.",
    "year_end": "Last publication year; equals year_start for a single year, including author-resolved slash dates.",
    "ustc_id": "USTC identifier stored as text; dash-only placeholders become missing.",
    "bibliographic_category": "Research categorization: Elements, other mathematical book, or nonmathematical historical witness retained outside release analyses.",
    "format": "Normalized bibliographical format; 2=Folio, 4=Quarto, 6=Sexto, 8=Octavo, 12=Duodecimo, 16=Sextodecimo, 18=Octodecimo.",
    "languages": "Comma-separated normalized bibliographic language names; not title-page language-transfer claims.",
    "elements_books": "Book coverage as retained in frozen Elements metadata, without silently revising it.",
    "suspected_reprint_of": "Suspected reprint/predecessor candidate from retained source links or explicit two-member clusters. Later year points to earlier year; equal-year direction uses known author confirmation, otherwise metadata completeness and a stable ID tie-break. Same-year direction does not establish chronology; no verified textual genealogy is claimed. See reprint_relationship_policy_2026-11-22.json and the resolution audit. Blank does not establish independence.",
    "notes": "Source qualifications or factual processing notes; no editorial task placeholders.",
    "holding_institution": "Explicitly recorded holding institution; not inferred from a website domain.",
    "shelfmark": "Shelfmark/copy description as retained by the source metadata.",
    "source_url": "Source-copy access link as recorded; not a blanket catalogue provenance claim.",
    "facsimile_url": "Recorded facsimile access link; may equal source_url.",
    "image_path": "Package-relative path to the selected permitted image; original file format retained.",
    "transcription_path": "Package-relative UTF-8 transcription path, when title text is available.",
    "transcription_source": "Reference to the separately imported transcription snapshot.",
    "transcription_method": "Recorded transcription method; unknown when absent from the source.",
    "image_examined": "Documented researcher examination: yes/no/unknown. File existence does not establish examination.",
    "has_illustration": "yes/no for assessed illustration presence on the selected title leaf, including relevant scenes, portraits, instruments, solids and mathematical diagrams; excludes printer/publisher devices, generic frames, ornament, arms alone and bleed-through. image unavailable = no image in the audited gallery; blank = not assessed; unknown = assessed but unresolved. Gallery witness filenames, hashes, reasons and scope are in scripts/inputs/illustration_review_2026-11-23.json; image absence from the deposit does not imply image unavailability.",
    "image_rights_statement": "Verbatim recorded rights statement for this source copy, not an assertion about every copy.",
    "image_rights_url": "Explicit rights URL, or a canonical licence URL identified by an explicit licence label.",
    "image_redistribution_status": "permitted/not_permitted/unclear for this package; restrictive or ambiguous statements are not automatically cleared.",
    "rights_basis": "Basis for interpreting recorded image rights; source metadata rather than a fresh institutional permission.",
    "rights_checked_date": "Date recorded rights metadata was interpreted; not the date a source website was independently audited.",
    "transcription_rights_statement": "Recorded transcription rights; unknown where none were supplied.",
    "source_id": "Deterministic identifier for a source-copy row, without introducing a second title-page identity.",
    "volume": "Volume label retained from source-copy metadata.",
    "source_image_filename": "Original filename identifying the exact source-copy image; not itself a package path.",
    "segment_id": "Deterministic identifier for an item/category/transcription span; can change when the source text changes.",
    "segment_order": "Established reading order, if available; not inferred from feature-column order.",
    "category_id": "Identifier defined in classification_scheme.csv.",
    "text": "Literal substring of the distributed transcription. Historical joined phrases are split and only uniquely aligned spans are exported; semantic category remains unverified unless separately reviewed.",
    "start_offset": "Zero-based inclusive Unicode code-point offset in the distributed transcription; always supplied for exported spans.",
    "end_offset": "Zero-based exclusive offset in that transcription; Python Unicode code-point indexing.",
    "review_status": "retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement.",
    "source_reference": "Package-relative source snapshot reference, with a JSON Pointer after # where applicable.",
    "annotation_id": "Deterministic identifier for an item/category decision.",
    "value": "Category-specific value; explicit no differs from missing annotation or unknown.",
    "method": "How a decision was obtained: historical import/replay, explicit membership/author curation, source_reading_approved_scheme, source_reading, or catalogue_subject_provenance. Catalogue subject provenance is not visual title-page review.",
    'annotation_performed': 'yes = an assessment or literal segment is recorded in the distributed tables; not_documented = no such record (not proof annotation never occurred). An unassessed placeholder is not a performed decision.',
    'annotated_by': 'Recoverable annotator, agent or computational process; uncertainty and mixed attribution are explicit. See annotation_provenance_reference.',
    'annotation_when': 'Documented annotation date/period, or not recovered. Snapshot dates are explicitly distinguished from annotation dates; no file modification times are used.',
    'annotation_model': 'Recovered or author-reported model identity, with attribution limits. Mixed phases and unknown models remain explicit; see provenance. Not the model writing this documentation.',
    'annotation_reasoning_effort': 'Reported/recovered reasoning effort, with unknown earlier phases explicit; no inference from model identity.',
    'annotation_prompt_status': 'recovered_task_request, partially_recovered, not_recovered, or not_documented. Recovery of a task request does not recover all context or follow-up decisions.',
    'annotation_prompt_reference': 'Bundled exact user task request(s), with JSON Pointer where applicable. Blank when not recovered; scheme definitions and reconstructed procedures are not substituted for original prompts.',
    'annotation_provenance_reference': 'Bundled provenance group recording attribution evidence, source references and recovery limitations.',
    'coverage_status': 'full = every item in coverage_scope has a recorded decision/span; partial = some scoped items lack records; unpopulated = no performed assessment/span recorded under this category. No claim about analytical usage or complete segment review.',
    'coverage_items': 'Distinct scoped items with recorded decisions (including uncertainty, excluding unassessed) or exported segments, according to coverage_basis. Held items are not counted.',
    'coverage_total': 'Explicit number of eligible items in coverage_scope. General categories use the 762 active corpus items; scoped exceptions are documented.',
    'coverage_scope': 'Population used for coverage: active corpus by default, 52-item Euclid-use scope, active Elements for catalogue inclusion basis, or active retained historical eight-way input items. Not a prevalence denominator.',
    'coverage_basis': 'For item categories: recorded assessed decisions. For segmentation: exported-span presence only; no negative decisions or whole-leaf completeness inferred.',
    "category_group": "segmentation, social_institutional, intellectual_positioning, mediating_acts, named_references, historical_categorization, source_reviewed, bibliographic_geography, or analysis_membership.",
    "label": "Human-readable category name.",
    "definition": "Meaning and scope of the category.",
    "applies_to": "segment for segmentation categories; item for annotations.",
    "value_type": "text, boolean, or enum; booleans use yes/no/unknown.",
    "allowed_values": "JSON array of permitted values, or [] for unrestricted text.",
    "decision_rule": "Operational rule or explicit retained-input boundary; no claim to a missing historical tagging algorithm.",
    "person_id": "Stable identifier derived from a literal normalized bibliographic name.",
    "preferred_name": "Retained bibliographic person name or normalized printing-place name; author-approved Florence and Leuven aliases are applied.",
    "identification_note": "Identification basis and limits, where necessary.",
    "relationship_type": "adapter for imported author/editor associations, or a source-supported source_author, editor, author_presenter or method_originator role; printing_place for places. Role wording and evidence distinguish attested roles from unreviewed associations.",
    "name_as_recorded": "Name token retained from the bibliographic author/editor field.",
    "role_as_recorded": "Explicit historical role wording, only when supported; not inferred from a metadata association.",
    "adapter_profile_id": "Literal joint author/editor grouping identifier; not an established textual genealogy.",
    "adapter_profile_label": "Complete frozen author/editor string defining the literal grouping.",
    "evidence_segment_id": "Explicit supporting segment, when established; no heuristic evidence attribution.",
    "place_id": "Stable identifier for a distinct retained printing-place label.",
    "place_as_recorded": "Printing-place token retained from frozen item metadata.",
}

ENUMS = {
    "source_comparison_status": ["matched", "corrected", "author_verified_text", "conflicting", "no_local_image", "missing_transcription", "absent"],
    "title_page_status": ["printed", "handwritten_substitute", "absent", "unverified"],
    "bibliographic_category": ["Elements", "other mathematical book", "nonmathematical historical witness"],
    "format": ["Folio", "Quarto", "Sexto", "Octavo", "Duodecimo", "Sextodecimo", "Octodecimo"],
    "image_examined": ["yes", "no", "unknown"],
    "has_illustration": ["yes", "no", "image unavailable", "unknown"],
    "image_redistribution_status": ["permitted", "not_permitted", "unclear"],
    "review_status": ["retained_unverified", "unreviewed", "reviewed"],
    "applies_to": ["item", "segment"],
    "value_type": ["text", "boolean", "enum"],
}

ENUMS["annotation_performed"] = ["yes", "not_documented"]
ENUMS["annotation_prompt_status"] = ["recovered_task_request", "partially_recovered", "not_recovered", "not_documented"]
ENUMS["coverage_status"] = ["full", "partial", "unpopulated"]
