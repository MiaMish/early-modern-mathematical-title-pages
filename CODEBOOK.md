# Codebook

**Title Pages of Early Modern Mathematical Books (1482–1705): Transcriptions, Metadata and Semantic Classifications**

Mia Joskowicz · Version 1.0.0

## Corpus

The dataset contains 805 bibliographical records, of which 762 were included in the analysis: 272 adaptations of Euclid’s *Elements* and 490 other mathematical works. Reprints are counted separately.

Corpus membership is recorded in `data/annotations.csv`. The following categories identify the principal analytical populations:

| Category | Items |
|---|---:|
| `in_comparison_1482_1705` | 762 |
| `in_elements_representatives_1482_1705` | 272 |
| `in_geography_1482_1705` | 272 |

Items belonging to a population have the value `yes`. The latter two category identifiers retain their historical names but refer to the current corpus of *Elements* adaptations. The populations overlap.

The 43 records excluded from the analysis are retained in the dataset.

## Data structure

The dataset consists of eleven linked CSV tables.

| Table | Contents |
|---|---|
| `items.csv` | Bibliographical records |
| `title_pages.csv` | Selected title pages and transcriptions |
| `title_page_sources.csv` | Source copies and associated rights information |
| `persons.csv` | Personal names |
| `places.csv` | Printing places |
| `item_persons.csv` | Relationships between items and persons |
| `item_places.csv` | Relationships between items and places |
| `classification_scheme.csv` | Analytical categories and their definitions |
| `annotations.csv` | Item-level classifications |
| `segments.csv` | Textual segments extracted from transcriptions |
| `annotation_evidence.csv` | Relationships between classifications and supporting textual segments |

Bibliographical records are identified by `item_id`. Each item has one selected title-page record but may have several source-copy records.

Personal names and printing places are derived from normalised bibliographical metadata. Person identifiers do not constitute a fully disambiguated authority file.

The primary and foreign keys of each table are listed in the table reference below. Machine-readable schemas are provided in [datapackage.json](datapackage.json).

## Values and conventions

All CSV files are encoded in UTF-8 and include column headers. Identifiers should be read as text.

Empty cells indicate missing values. An absent annotation should not be interpreted as a negative classification.

Where applicable, the following values are distinguished:

| Value | Meaning |
|---|---|
| `yes` | Positive classification |
| `no` | Negative classification |
| `uncertain` | Classification could not be determined with sufficient confidence |
| `unknown` | Information is unknown |
| `unassessed` | No assessment was recorded |

Permitted values vary by category and are specified in `classification_scheme.csv`.

Textual offsets are zero-based Unicode code-point offsets in the distributed transcriptions. The start offset is inclusive and the end offset is exclusive.

The annotation review status distinguishes documented source readings from imported or historical interpretations. A status of `reviewed` does not necessarily indicate individual verification by the author. See [annotation methodology](provenance/METHODS.md).

## Analytical categories

The complete category definitions, classification criteria, permitted values, coverage and annotation provenance are provided in [classification_scheme.csv](data/classification_scheme.csv).

The 23 core title-page categories are identified by the prefix `tp_`. Additional categories address specific historical questions and may apply to smaller populations.

### Category coverage

| Categories | Scope |
|---|---|
| `euclid_use_*` | 52 other mathematical works explicitly naming Euclid |
| `tp_book_coverage_explicit` | 272 *Elements* adaptations |
| `has_clavius_reference` | 272 *Elements* adaptations |
| `has_commandino_reference` | 272 *Elements* adaptations |
| `tp_adapter_explanatory_role` | 272 *Elements* adaptations |
| `tp_ancient_scholar_authority` | 762 items |
| `adapter_profile_print_extent` | 272 *Elements* adaptations, grouped into 115 adapter profiles |
| `credential_type_*` | 312 items with institutional credentials, including 137 *Elements* adaptations |

Categories are not necessarily mutually exclusive. Missing classifications outside a category's scope do not constitute negative findings.

### Coverage and denominators

The fields `coverage_items`, `coverage_total` and `coverage_scope` describe the extent of recorded annotations. They do not necessarily define the denominators used in the article.

Descriptive proportions may include uncertain classifications in the denominator, whereas binary statistical models exclude them. Category-specific denominators and filtering procedures are documented in [analysis/METHODS.md](analysis/METHODS.md).

## Historical classifications

The dataset also retains classifications produced during earlier stages of the research, including lexical and heuristic classifications and representative-level groupings. These are distinguished from the subsequent source-reviewed classifications through their category identifiers, methods and review status.

Historical annotation populations may differ from the current analytical corpus. Their definitions and original inputs are retained for methodological documentation and dataset reconstruction.

See [development history](provenance/DEVELOPMENT_HISTORY.md) and [annotation methodology](provenance/METHODS.md).

## Related documentation

- [README.md](README.md) — dataset overview and reproduction instructions.
- [analysis/METHODS.md](analysis/METHODS.md) — quantitative methods and analytical definitions.
- [provenance/METHODS.md](provenance/METHODS.md) — annotation procedures and provenance.
- [LICENSE.md](LICENSE.md) — rights and licensing.
- [datapackage.json](datapackage.json) — machine-readable data schemas.

## Table reference

### items.csv

Included bibliographic items; item is a neutral research unit.

Primary key: `item_id`.

Foreign keys: `suspected_reprint_of` → `items.item_id`.

| Column | Definition | Values |
|---|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. | See definition / category |
| `short_title` | Identifying title from frozen metadata or an explicit source-based correction in scripts/inputs/metadata_corrections.json; empty where still unknown. | See definition / category |
| `year_start` | First publication year, with explicitly documented author-selected single-year decisions applied. | See definition / category |
| `year_end` | Last publication year; equals year_start for a single year, including author-resolved slash dates. | See definition / category |
| `ustc_id` | USTC identifier stored as text; dash-only placeholders become missing. | See definition / category |
| `bibliographic_category` | Research categorization: Elements, other mathematical book, or nonmathematical historical witness retained outside release analyses. | `Elements`, `other mathematical book`, `nonmathematical historical witness` |
| `format` | Normalized bibliographical format; 2=Folio, 4=Quarto, 6=Sexto, 8=Octavo, 12=Duodecimo, 16=Sextodecimo, 18=Octodecimo. | `Folio`, `Quarto`, `Sexto`, `Octavo`, `Duodecimo`, `Sextodecimo`, `Octodecimo` |
| `languages` | Comma-separated normalized bibliographic language names; not title-page language-transfer claims. | See definition / category |
| `elements_books` | Book coverage as retained in frozen Elements metadata, without silently revising it. | See definition / category |
| `suspected_reprint_of` | Suspected reprint/predecessor candidate from retained source links or explicit two-member clusters. Later year points to earlier year; equal-year direction uses known author confirmation, otherwise metadata completeness and a stable ID tie-break. Same-year direction does not establish chronology; no verified textual genealogy is claimed. See reprint_relationship_policy_2026-11-22.json and the resolution audit. Blank does not establish independence. | See definition / category |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. | See definition / category |

### title_pages.csv

One title-page record per item; selected image and transcription access.

Primary key: `item_id`.

Foreign keys: `item_id` → `items.item_id`.

| Column | Definition | Values |
|---|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. | See definition / category |
| `title_page_status` | printed or handwritten_substitute where established by source inspection/author decision; absent for an established missing title page; unverified otherwise. Unavailable text does not establish absence. | `printed`, `handwritten_substitute`, `absent`, `unverified` |
| `source_comparison_status` | matched/corrected: visual title identity and available-imprint comparison, not a full diplomatic proofread or proof of original physical-copy provenance; conflicting: unresolved work/printing/page/text discrepancy, withheld from title-page analysis; author_verified_text: EiP text verified by the author without a local image inspection; no_local_image: imported text remains unverified; missing_transcription: no usable text; absent: established no separate title page. Details and inspected image hashes are in scripts/inputs/source_comparison.json. | `matched`, `corrected`, `author_verified_text`, `conflicting`, `no_local_image`, `missing_transcription`, `absent` |
| `holding_institution` | Explicitly recorded holding institution; not inferred from a website domain. | See definition / category |
| `shelfmark` | Shelfmark/copy description as retained by the source metadata. | See definition / category |
| `source_url` | Source-copy access link as recorded; not a blanket catalogue provenance claim. | See definition / category |
| `facsimile_url` | Recorded facsimile access link; may equal source_url. | See definition / category |
| `image_path` | Package-relative path to the selected permitted image; original file format retained. | See definition / category |
| `transcription_path` | Package-relative UTF-8 transcription path, when title text is available. | See definition / category |
| `transcription_source` | Reference to the separately imported transcription snapshot. | See definition / category |
| `transcription_method` | Recorded transcription method; unknown when absent from the source. | See definition / category |
| `image_examined` | Documented researcher examination: yes/no/unknown. File existence does not establish examination. | `yes`, `no`, `unknown` |
| `has_illustration` | yes/no for assessed illustration presence on the selected title leaf, including relevant scenes, portraits, instruments, solids and mathematical diagrams; excludes printer/publisher devices, generic frames, ornament, arms alone and bleed-through. image unavailable = no image in the audited gallery; blank = not assessed; unknown = assessed but unresolved. Gallery witness filenames, hashes, reasons and scope are in scripts/inputs/illustration_review_2026-11-23.json; image absence from the deposit does not imply image unavailability. | `yes`, `no`, `image unavailable`, `unknown` |
| `image_rights_statement` | Verbatim recorded rights statement for this source copy, not an assertion about every copy. | See definition / category |
| `image_rights_url` | Explicit rights URL, or a canonical licence URL identified by an explicit licence label. | See definition / category |
| `image_redistribution_status` | permitted/not_permitted/unclear for this package; restrictive or ambiguous statements are not automatically cleared. | `permitted`, `not_permitted`, `unclear` |
| `rights_basis` | Basis for interpreting recorded image rights; source metadata rather than a fresh institutional permission. | See definition / category |
| `rights_checked_date` | Date recorded rights metadata was interpreted; not the date a source website was independently audited. | See definition / category |
| `transcription_rights_statement` | Recorded transcription rights; unknown where none were supplied. | See definition / category |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. | See definition / category |

### title_page_sources.csv

All retained source-copy references and their individual image rights.

Primary key: `source_id`.

Foreign keys: `item_id` → `items.item_id`.

| Column | Definition | Values |
|---|---|---|
| `source_id` | Deterministic identifier for a source-copy row, without introducing a second title-page identity. | See definition / category |
| `item_id` | Stable item key, preserved verbatim from the research inputs. | See definition / category |
| `source_url` | Source-copy access link as recorded; not a blanket catalogue provenance claim. | See definition / category |
| `facsimile_url` | Recorded facsimile access link; may equal source_url. | See definition / category |
| `shelfmark` | Shelfmark/copy description as retained by the source metadata. | See definition / category |
| `volume` | Volume label retained from source-copy metadata. | See definition / category |
| `source_image_filename` | Original filename identifying the exact source-copy image; not itself a package path. | See definition / category |
| `image_rights_statement` | Verbatim recorded rights statement for this source copy, not an assertion about every copy. | See definition / category |
| `image_rights_url` | Explicit rights URL, or a canonical licence URL identified by an explicit licence label. | See definition / category |
| `image_redistribution_status` | permitted/not_permitted/unclear for this package; restrictive or ambiguous statements are not automatically cleared. | `permitted`, `not_permitted`, `unclear` |
| `rights_basis` | Basis for interpreting recorded image rights; source metadata rather than a fresh institutional permission. | See definition / category |
| `rights_checked_date` | Date recorded rights metadata was interpreted; not the date a source website was independently audited. | See definition / category |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. | See definition / category |

### segments.csv

Selected extracted textual features, not a reconstructed reading sequence.

Primary key: `segment_id`.

Foreign keys: `item_id` → `items.item_id`; `category_id` → `classification_scheme.category_id`.

| Column | Definition | Values |
|---|---|---|
| `segment_id` | Deterministic identifier for an item/category/transcription span; can change when the source text changes. | See definition / category |
| `item_id` | Stable item key, preserved verbatim from the research inputs. | See definition / category |
| `segment_order` | Established reading order, if available; not inferred from feature-column order. | See definition / category |
| `category_id` | Identifier defined in classification_scheme.csv. | See definition / category |
| `text` | Literal substring of the distributed transcription. Historical joined phrases are split and only uniquely aligned spans are exported; semantic category remains unverified unless separately reviewed. | See definition / category |
| `start_offset` | Zero-based inclusive Unicode code-point offset in the distributed transcription; always supplied for exported spans. | See definition / category |
| `end_offset` | Zero-based exclusive offset in that transcription; Python Unicode code-point indexing. | See definition / category |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. | `retained_unverified`, `unreviewed`, `reviewed` |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. | See definition / category |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. | See definition / category |

### annotations.csv

Historical interpretations, explicitly source-reviewed tp_ decisions, documented inclusion rationales, bibliographic geography, and analysis memberships; method and review_status distinguish their evidence.

Primary key: `annotation_id`.

Foreign keys: `item_id` → `items.item_id`; `category_id` → `classification_scheme.category_id`.

| Column | Definition | Values |
|---|---|---|
| `annotation_id` | Deterministic identifier for an item/category decision. | See definition / category |
| `item_id` | Stable item key, preserved verbatim from the research inputs. | See definition / category |
| `category_id` | Identifier defined in classification_scheme.csv. | See definition / category |
| `value` | Category-specific value; explicit no differs from missing annotation or unknown. | See definition / category |
| `method` | How a decision was obtained: historical import/replay, explicit membership/author curation, source_reading_approved_scheme, source_reading, or catalogue_subject_provenance. Catalogue subject provenance is not visual title-page review. | See definition / category |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. | See definition / category |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. | `retained_unverified`, `unreviewed`, `reviewed` |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. | See definition / category |

### annotation_evidence.csv

Historical lexical-trigger links and direct wording links for source-reviewed tp_ decisions. Methods and category namespaces distinguish computational triggers from semantic readings.

Primary key: `annotation_id`, `segment_id`.

Foreign keys: `annotation_id` → `annotations.annotation_id`; `segment_id` → `segments.segment_id`.

| Column | Definition | Values |
|---|---|---|
| `annotation_id` | Deterministic identifier for an item/category decision. | See definition / category |
| `segment_id` | Deterministic identifier for an item/category/transcription span; can change when the source text changes. | See definition / category |

### classification_scheme.csv

Segmentation, semantic, historical, bibliographic-geography and analysis-membership definitions.

Primary key: `category_id`.

Foreign keys: none.

| Column | Definition | Values |
|---|---|---|
| `category_id` | Identifier defined in classification_scheme.csv. | See definition / category |
| `category_group` | segmentation, social_institutional, intellectual_positioning, mediating_acts, named_references, historical_categorization, source_reviewed, bibliographic_geography, or analysis_membership. | See definition / category |
| `annotation_performed` | yes = an assessment or literal segment is recorded in the distributed tables; not_documented = no such record (not proof annotation never occurred). An unassessed placeholder is not a performed decision. | `yes`, `not_documented` |
| `annotated_by` | Recoverable annotator, agent or computational process; uncertainty and mixed attribution are explicit. See annotation_provenance_reference. | See definition / category |
| `annotation_when` | Documented annotation date/period, or not recovered. Snapshot dates are explicitly distinguished from annotation dates; no file modification times are used. | See definition / category |
| `annotation_model` | Recovered or author-reported model identity, with attribution limits. Mixed phases and unknown models remain explicit; see provenance. Not the model writing this documentation. | See definition / category |
| `annotation_reasoning_effort` | Reported/recovered reasoning effort, with unknown earlier phases explicit; no inference from model identity. | See definition / category |
| `annotation_prompt_status` | recovered_task_request, partially_recovered, not_recovered, or not_documented. Recovery of a task request does not recover all context or follow-up decisions. | `recovered_task_request`, `partially_recovered`, `not_recovered`, `not_documented` |
| `annotation_prompt_reference` | Bundled exact user task request(s), with JSON Pointer where applicable. Blank when not recovered; scheme definitions and reconstructed procedures are not substituted for original prompts. | See definition / category |
| `annotation_provenance_reference` | Bundled provenance group recording attribution evidence, source references and recovery limitations. | See definition / category |
| `coverage_status` | full = every item in coverage_scope has a recorded decision/span; partial = some scoped items lack records; unpopulated = no performed assessment/span recorded under this category. No claim about analytical usage or complete segment review. | `full`, `partial`, `unpopulated` |
| `coverage_items` | Distinct scoped items with recorded decisions (including uncertainty, excluding unassessed) or exported segments, according to coverage_basis. Held items are not counted. | See definition / category |
| `coverage_total` | Explicit number of eligible items in coverage_scope. General categories use the 762 active corpus items; scoped exceptions are documented. | See definition / category |
| `coverage_scope` | Population used for coverage: active corpus by default, 52-item Euclid-use scope, active Elements for catalogue inclusion basis, or active retained historical eight-way input items. Not a prevalence denominator. | See definition / category |
| `coverage_basis` | For item categories: recorded assessed decisions. For segmentation: exported-span presence only; no negative decisions or whole-leaf completeness inferred. | See definition / category |
| `label` | Human-readable category name. | See definition / category |
| `definition` | Meaning and scope of the category. | See definition / category |
| `applies_to` | segment for segmentation categories; item for annotations. | `item`, `segment` |
| `value_type` | text, boolean, or enum; booleans use yes/no/unknown. | `text`, `boolean`, `enum` |
| `allowed_values` | JSON array of permitted values, or [] for unrestricted text. | See definition / category |
| `decision_rule` | Operational rule or explicit retained-input boundary; no claim to a missing historical tagging algorithm. | See definition / category |

### persons.csv

Literal bibliographic name identities and explicitly labelled anonymous grouping placeholders; authority disambiguation is incomplete.

Primary key: `person_id`.

Foreign keys: none.

| Column | Definition | Values |
|---|---|---|
| `person_id` | Stable identifier derived from a literal normalized bibliographic name. | See definition / category |
| `preferred_name` | Retained bibliographic person name or normalized printing-place name; author-approved Florence and Leuven aliases are applied. | See definition / category |
| `identification_note` | Identification basis and limits, where necessary. | See definition / category |

### item_persons.csv

Bibliographic person relationships and literal adapter-profile groupings.

Primary key: `item_id`, `person_id`, `relationship_type`.

Foreign keys: `item_id` → `items.item_id`; `person_id` → `persons.person_id`; `evidence_segment_id` → `segments.segment_id`.

| Column | Definition | Values |
|---|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. | See definition / category |
| `person_id` | Stable identifier derived from a literal normalized bibliographic name. | See definition / category |
| `relationship_type` | adapter for imported author/editor associations, or a source-supported source_author, editor, author_presenter or method_originator role; printing_place for places. Role wording and evidence distinguish attested roles from unreviewed associations. | See definition / category |
| `name_as_recorded` | Name token retained from the bibliographic author/editor field. | See definition / category |
| `role_as_recorded` | Explicit historical role wording, only when supported; not inferred from a metadata association. | See definition / category |
| `adapter_profile_id` | Literal joint author/editor grouping identifier; not an established textual genealogy. | See definition / category |
| `adapter_profile_label` | Complete frozen author/editor string defining the literal grouping. | See definition / category |
| `evidence_segment_id` | Explicit supporting segment, when established; no heuristic evidence attribution. | See definition / category |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. | See definition / category |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. | `retained_unverified`, `unreviewed`, `reviewed` |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. | See definition / category |

### places.csv

Distinct printing-place labels from frozen metadata.

Primary key: `place_id`.

Foreign keys: none.

| Column | Definition | Values |
|---|---|---|
| `place_id` | Stable identifier for a distinct retained printing-place label. | See definition / category |
| `preferred_name` | Retained bibliographic person name or normalized printing-place name; author-approved Florence and Leuven aliases are applied. | See definition / category |
| `identification_note` | Identification basis and limits, where necessary. | See definition / category |

### item_places.csv

Printing places attributed to items in frozen metadata.

Primary key: `item_id`, `place_id`, `relationship_type`.

Foreign keys: `item_id` → `items.item_id`; `place_id` → `places.place_id`.

| Column | Definition | Values |
|---|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. | See definition / category |
| `place_id` | Stable identifier for a distinct retained printing-place label. | See definition / category |
| `relationship_type` | adapter for imported author/editor associations, or a source-supported source_author, editor, author_presenter or method_originator role; printing_place for places. Role wording and evidence distinguish attested roles from unreviewed associations. | See definition / category |
| `place_as_recorded` | Printing-place token retained from frozen item metadata. | See definition / category |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. | See definition / category |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. | See definition / category |

