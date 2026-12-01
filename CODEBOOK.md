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

Descriptive proportions may include uncertain classifications in the denominator, whereas binary statistical models exclude them. The article reports its statistical denominators. For dataset reuse, determine the assessed population from each category’s scope and recorded values.

## Historical classifications

The dataset also retains classifications produced during earlier stages of the research, including lexical and heuristic classifications and representative-level groupings. These are distinguished from the subsequent source-reviewed classifications through their category identifiers, methods and review status.

Historical annotation populations may differ from the current analytical corpus. Category definitions, methods and review status distinguish these layers. See [annotation methodology](provenance/METHODS.md).

## Related documentation

- [README.md](README.md) — dataset overview and access.
- [provenance/METHODS.md](provenance/METHODS.md) — annotation procedures and limitations.
- [LICENSE.md](LICENSE.md) — rights and licensing.
- [datapackage.json](datapackage.json) — machine-readable data schemas.

## Table reference

### items.csv

Included bibliographic items; item is a neutral research unit.

Primary key: `item_id`.

| Field | Description |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `short_title` | Identifying title from bibliographical metadata or a source-based correction; empty where unknown. |
| `year_start` | First publication year, with explicitly documented author-selected single-year decisions applied. |
| `year_end` | Last publication year; equals year_start for a single year, including author-resolved slash dates. |
| `ustc_id` | USTC identifier stored as text; dash-only placeholders become missing. |
| `bibliographic_category` | Research categorization: Elements, other mathematical book, or nonmathematical historical witness retained outside release analyses. |
| `format` | Normalized bibliographical format; 2=Folio, 4=Quarto, 6=Sexto, 8=Octavo, 12=Duodecimo, 16=Sextodecimo, 18=Octodecimo. |
| `languages` | Comma-separated normalized bibliographic language names; not title-page language-transfer claims. |
| `elements_books` | Book coverage as retained in frozen Elements metadata, without silently revising it. |
| `suspected_reprint_of` | Suspected reprint/predecessor candidate from retained source links or explicit two-member clusters. Later year points to earlier year; equal-year direction uses known author confirmation, otherwise metadata completeness and a stable ID tie-break. Same-year direction does not establish chronology; no verified textual genealogy is claimed. See reprint_relationship_policy_2026-11-22.json and the resolution audit. Blank does not establish independence. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### title_pages.csv

One title-page record per item; selected image and transcription access.

Primary key: `item_id`.

| Field | Description |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `title_page_status` | printed or handwritten_substitute where established by source inspection/author decision; absent for an established missing title page; unverified otherwise. Unavailable text does not establish absence. |
| `source_comparison_status` | matched/corrected: title identity and available-imprint comparison, without a full diplomatic proofread; author_verified_text: complete EiP text verified by the author without local image inspection; conflicting: unresolved discrepancy, excluded from analysis; no_local_image: unverified imported text; missing_transcription: no usable text; absent: no separate title page. |
| `holding_institution` | Explicitly recorded holding institution; not inferred from a website domain. |
| `shelfmark` | Shelfmark/copy description as retained by the source metadata. |
| `source_url` | Source-copy access link as recorded; not a blanket catalogue provenance claim. |
| `facsimile_url` | Recorded facsimile access link; may equal source_url. |
| `image_path` | Package-relative path to the selected permitted image; original file format retained. |
| `transcription_path` | Package-relative UTF-8 transcription path, when title text is available. |
| `transcription_method` | Recorded transcription method; unknown when absent from the source. |
| `image_examined` | Documented researcher examination: yes/no/unknown. File existence does not establish examination. |
| `has_illustration` | Illustration presence on the selected title leaf, excluding printer devices, generic ornament and arms alone. image unavailable means no image was available during assessment; blank means unassessed. Absence of an image from this deposit does not mean it was unavailable during research. |
| `image_rights_statement` | Verbatim recorded rights statement for this source copy, not an assertion about every copy. |
| `image_rights_url` | Explicit rights URL, or a canonical licence URL identified by an explicit licence label. |
| `image_redistribution_status` | permitted/not_permitted/unclear for this package; restrictive or ambiguous statements are not automatically cleared. |
| `rights_basis` | Basis for interpreting recorded image rights; source metadata rather than a fresh institutional permission. |
| `rights_checked_date` | Date recorded rights metadata was interpreted; not the date a source website was independently audited. |
| `transcription_rights_statement` | Recorded transcription rights; unknown where none were supplied. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### title_page_sources.csv

All retained source-copy references and their individual image rights.

Primary key: `source_id`.

| Field | Description |
|---|---|
| `source_id` | Deterministic identifier for a source-copy row, without introducing a second title-page identity. |
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `source_url` | Source-copy access link as recorded; not a blanket catalogue provenance claim. |
| `facsimile_url` | Recorded facsimile access link; may equal source_url. |
| `shelfmark` | Shelfmark/copy description as retained by the source metadata. |
| `volume` | Volume label retained from source-copy metadata. |
| `source_image_filename` | Original filename identifying the exact source-copy image; not itself a package path. |
| `image_rights_statement` | Verbatim recorded rights statement for this source copy, not an assertion about every copy. |
| `image_rights_url` | Explicit rights URL, or a canonical licence URL identified by an explicit licence label. |
| `image_redistribution_status` | permitted/not_permitted/unclear for this package; restrictive or ambiguous statements are not automatically cleared. |
| `rights_basis` | Basis for interpreting recorded image rights; source metadata rather than a fresh institutional permission. |
| `rights_checked_date` | Date recorded rights metadata was interpreted; not the date a source website was independently audited. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### segments.csv

Selected extracted textual features, not a reconstructed reading sequence.

Primary key: `segment_id`.

| Field | Description |
|---|---|
| `segment_id` | Deterministic identifier for an item/category/transcription span; can change when the source text changes. |
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `segment_order` | Established reading order, if available; not inferred from feature-column order. |
| `category_id` | Identifier defined in classification_scheme.csv. |
| `text` | Literal substring of the distributed transcription. Historical joined phrases are split and only uniquely aligned spans are exported; semantic category remains unverified unless separately reviewed. |
| `start_offset` | Zero-based inclusive Unicode code-point offset in the distributed transcription; always supplied for exported spans. |
| `end_offset` | Zero-based exclusive offset in that transcription; Python Unicode code-point indexing. |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### annotations.csv

Historical interpretations, explicitly source-reviewed tp_ decisions, documented inclusion rationales, bibliographic geography, and analysis memberships; method and review_status distinguish their evidence.

Primary key: `annotation_id`.

| Field | Description |
|---|---|
| `annotation_id` | Deterministic identifier for an item/category decision. |
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `category_id` | Identifier defined in classification_scheme.csv. |
| `value` | Category-specific value; explicit no differs from missing annotation or unknown. |
| `method` | How a decision was obtained: historical import/replay, explicit membership/author curation, source_reading_approved_scheme, source_reading, or catalogue_subject_provenance. Catalogue subject provenance is not visual title-page review. |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### annotation_evidence.csv

Historical lexical-trigger links and direct wording links for source-reviewed tp_ decisions. Methods and category namespaces distinguish computational triggers from semantic readings.

Primary key: `annotation_id`, `segment_id`.

| Field | Description |
|---|---|
| `annotation_id` | Deterministic identifier for an item/category decision. |
| `segment_id` | Deterministic identifier for an item/category/transcription span; can change when the source text changes. |

### classification_scheme.csv

Segmentation, semantic, historical, bibliographic-geography and analysis-membership definitions.

Primary key: `category_id`.

| Field | Description |
|---|---|
| `category_id` | Identifier defined in classification_scheme.csv. |
| `category_group` | segmentation, social_institutional, intellectual_positioning, mediating_acts, named_references, historical_categorization, source_reviewed, bibliographic_geography, or analysis_membership. |
| `annotation_performed` | yes = an assessment or literal segment is recorded in the distributed tables; not_documented = no such record (not proof annotation never occurred). An unassessed placeholder is not a performed decision. |
| `annotated_by` | Recoverable annotator, agent or computational process; uncertainty and mixed attribution are explicit. See annotation_provenance_reference. |
| `annotation_when` | Documented annotation date/period, or not recovered. Snapshot dates are explicitly distinguished from annotation dates; no file modification times are used. |
| `annotation_model` | Recovered or author-reported model identity, with attribution limits. Mixed phases and unknown models remain explicit; see provenance. Not the model writing this documentation. |
| `annotation_reasoning_effort` | Reported/recovered reasoning effort, with unknown earlier phases explicit; no inference from model identity. |
| `coverage_status` | full = every item in coverage_scope has a recorded decision/span; partial = some scoped items lack records; unpopulated = no performed assessment/span recorded under this category. No claim about analytical usage or complete segment review. |
| `coverage_items` | Distinct scoped items with recorded decisions (including uncertainty, excluding unassessed) or exported segments, according to coverage_basis. Held items are not counted. |
| `coverage_total` | Explicit number of eligible items in coverage_scope. General categories use the 762 active corpus items; scoped exceptions are documented. |
| `coverage_scope` | Population used for coverage: active corpus by default, 52-item Euclid-use scope, active Elements for catalogue inclusion basis, or active retained historical eight-way input items. Not a prevalence denominator. |
| `coverage_basis` | For item categories: recorded assessed decisions. For segmentation: exported-span presence only; no negative decisions or whole-leaf completeness inferred. |
| `label` | Human-readable category name. |
| `definition` | Meaning and scope of the category. |
| `applies_to` | segment for segmentation categories; item for annotations. |
| `value_type` | text, boolean, or enum; booleans use yes/no/unknown. |
| `allowed_values` | JSON array of permitted values, or [] for unrestricted text. |
| `decision_rule` | Operational rule or explicit retained-input boundary; no claim to a missing historical tagging algorithm. |

### persons.csv

Literal bibliographic name identities and explicitly labelled anonymous grouping placeholders; authority disambiguation is incomplete.

Primary key: `person_id`.

| Field | Description |
|---|---|
| `person_id` | Stable identifier derived from a literal normalized bibliographic name. |
| `preferred_name` | Retained bibliographic person name or normalized printing-place name; author-approved Florence and Leuven aliases are applied. |
| `identification_note` | Identification basis and limits, where necessary. |

### item_persons.csv

Bibliographic person relationships and literal adapter-profile groupings.

Primary key: `item_id`, `person_id`, `relationship_type`.

| Field | Description |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `person_id` | Stable identifier derived from a literal normalized bibliographic name. |
| `relationship_type` | adapter for imported author/editor associations, or a source-supported source_author, editor, author_presenter or method_originator role; printing_place for places. Role wording and evidence distinguish attested roles from unreviewed associations. |
| `name_as_recorded` | Name token retained from the bibliographic author/editor field. |
| `role_as_recorded` | Explicit historical role wording, only when supported; not inferred from a metadata association. |
| `adapter_profile_id` | Literal joint author/editor grouping identifier; not an established textual genealogy. |
| `adapter_profile_label` | Complete frozen author/editor string defining the literal grouping. |
| `evidence_segment_id` | Explicit supporting segment, when established; no heuristic evidence attribution. |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### places.csv

Distinct printing-place labels from frozen metadata.

Primary key: `place_id`.

| Field | Description |
|---|---|
| `place_id` | Stable identifier for a distinct retained printing-place label. |
| `preferred_name` | Retained bibliographic person name or normalized printing-place name; author-approved Florence and Leuven aliases are applied. |
| `identification_note` | Identification basis and limits, where necessary. |

### item_places.csv

Printing places attributed to items in frozen metadata.

Primary key: `item_id`, `place_id`, `relationship_type`.

| Field | Description |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `place_id` | Stable identifier for a distinct retained printing-place label. |
| `relationship_type` | adapter for imported author/editor associations, or a source-supported source_author, editor, author_presenter or method_originator role; printing_place for places. Role wording and evidence distinguish attested roles from unreviewed associations. |
| `place_as_recorded` | Printing-place token retained from frozen item metadata. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

