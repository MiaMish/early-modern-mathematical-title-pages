# Codebook

**Title Pages of Early Modern Mathematical Books (1482–1705): Transcriptions, Metadata and Semantic Classifications**

Mia Joskowicz · Version 1.0.0.

## Corpus and units

The release stores 805 bibliographical records. The active analytical corpus contains 762 items: 272 Elements adaptations and 490 other mathematical works. The 30 fixed holds and 13 full-transcription exclusions remain stored but are outside current analytical denominators. All active items have accepted full own-item title-page transcriptions. Reprints count separately.

Select `in_comparison_1482_1705=yes` in `data/annotations.csv` and join to `data/items.csv` by `item_id`. The legacy identifiers `in_elements_representatives_1482_1705` and `in_geography_1482_1705` select the 272 active Elements items; their names do not impose historical representative filtering. Memberships overlap and must not be added.

## Tables, identifiers and relationships

`items.csv` identifies bibliographical units; `title_pages.csv` has one selected title-page record per item. `title_page_sources.csv` records multiple source-copy witnesses, not additional analytical items. `persons.csv` and `places.csv` use literal normalized metadata labels rather than complete authority disambiguation; their links are in `item_persons.csv` and `item_places.csv`.

`annotations.csv` contains item/category decisions. `segments.csv` contains literal transcription spans and `annotation_evidence.csv` links those spans to decisions. `classification_scheme.csv` defines each `category_id`, allowed values, decision rules, coverage and annotation provenance. Former-to-canonical identifiers and duplicate corrections remain in `scripts/inputs/item_merges.json`.

## Values, missing data and review

CSV is UTF-8 with a header row. Read identifiers as text. Empty cells are missing; absent annotations are not negative findings. Allowed field values are shown below; category-specific values are JSON arrays in `classification_scheme.csv`. `yes`, `no`, `uncertain`, `unknown` and `unassessed` are distinct where allowed: uncertainty is an assessed interpretive ambiguity; unassessed means no qualifying assessment. For illustration presence, `image unavailable` is an explicit gallery state and blank means not assessed.

`reviewed` records a documented source reading and can denote agent review under author-approved rules. It does not imply individual author verification or independent human double coding. `retained_unverified` identifies historical interpretations; `unreviewed` identifies imported/unassessed associations. See each source reference and annotation attribution. Offsets are zero-based Unicode code points, inclusive at `start_offset` and exclusive at `end_offset`, in the distributed transcription.

Coverage counts are not prevalence denominators. `coverage_items` counts recorded assessed decisions (including uncertainty, excluding unassessed) or exported-span presence within `coverage_scope`; `coverage_total` counts eligible items. Binary rates generally use yes/(yes+no), whereas specified article tables use all eligible items. See [analytical methods](analysis/METHODS.md).

## Current categories and analytical scope

The 23-category `tp_` core scheme records own-item source readings. Extensions use their explicit scopes; missing rows outside scope are not negative. The complete definitions, exclusions, allowed values and attribution are in [classification_scheme.csv](data/classification_scheme.csv). The following scopes describe current coverage, not the larger populations retained in dated review inputs.

### Euclid-use functions

Nine overlapping `euclid_use_` functions cover the 52 active other-mathematical items explicitly naming Euclid. Authority, foundation, methodological model, extraction/incorporation, practical foundation, reorganization, correction/contestation, interpretation and accompanying work remain distinct. A bare name alone does not establish authority; uncertainty remains separate.

### Explicit Elements book coverage

`tp_book_coverage_explicit` covers the 272 active Elements items. It records an explicit count, numbered book or identifiable range of Elements books advertised on the selected leaf. It measures advertised coverage rather than complete book contents; unrelated book counts, volume numbers and catalogue-only descriptions do not qualify. Definitions and accepted item-specific clarifications are in `scripts/inputs/book_coverage_scheme_2026-11-24.json`.

### Clavius and Commandino references

`has_clavius_reference` and `has_commandino_reference` cover the 272 active Elements items and include own editions and advertised accompanying works. The narrower `tp_clavius_source_following` records explicit source-use claims. These categories are separate from book coverage and do not by themselves establish that the main Elements text follows the named scholar.

### Explanatory role and ancient scholarly authority

`tp_adapter_explanatory_role` covers the 272 active Elements items. It includes explanation, commentary, scholia and related exposition associated with an early modern adapter, including credited source adapters; it does not assert originality or count explain verbs. Of 78 positive decisions, 69 target Elements material directly; nine target other material on the selected leaf. `tp_ancient_scholar_authority` covers all 762 active items and records explicit scholarly praise, reliance, warrants or exemplars involving ancient/Byzantine scholarship; bare names, work lists and language labels alone do not qualify.

### Adapter printing geography

`adapter_profile_print_extent` uses the complete joint metadata adapter profile across 272 active Elements items (115 profiles). `adapter_person_print_extents` instead pools existing person-ID associations across profiles; it is a separate supplement. Fixed study regions are neither modern countries nor dated sovereignties. Missing places leave full extent unassessed; they are not inferred. Joint-profile grouping and model clustering have distinct documented definitions.

### Institutional credentials and affiliations

`tp_institutional_credential` and `tp_jesuit_affiliation` use advertised title-page wording, not inferred biography. Contributor scope includes credited early-modern source authors and accompanying-work contributors where defined. Six overlapping `credential_type_` categories cover the 312 credential-positive items (137 Elements / 175 other mathematics): academic/educational, learned/artistic society or academy, religious/ecclesiastical, court/household, civic/public administration and military/naval. Uncertain types are not positives; outside-scope absence is not a negative. Conditional credential tables use fixed 137/175/312 denominators; the article's language tables have separately documented denominators.

## Historical classifications and provenance

Retained lexical/heuristic markers and the provisional eight-way typology are distinct from source-reviewed classifications. Original representative-level rules can aggregate reprint groups and can be broader than their labels. Their replay preserves 30,856 historical decisions and the 78-item historical typology; those are historical validation populations, not current corpus counts. Missing historical decisions are not filled from another edition. Historical novelty is a keyword marker rather than a source-reviewed innovation census.

Dated extension inputs retain earlier 278-Elements/775-item populations. Current coverage is in the released classification dictionary; current results are in `results/article/`. [Development history](provenance/DEVELOPMENT_HISTORY.md) preserves the superseded numerical summaries, corrections and methodological decisions. `provenance/REFERENCES.csv` identifies historical attachment references whose bytes are not distributed.

## Source rights and reproducibility

Images and transcription origins are copy-specific. A bundled image or matched title identity does not prove a full diplomatic proofread or original physical-copy provenance. Historical unknown rights fields are interpreted alongside [source-group provenance](provenance/RIGHTS_REVIEW.md). Original research contributions are CC BY 4.0; code is MIT; EiP version-2 imports retain CC BY-NC 4.0 and BnF descriptive metadata retains Etalab attribution. USTC metadata is acknowledged and retained on the author-directed basis in `provenance/SOURCE_RIGHTS.json`; no licence or copyright status is assigned to it.

`python3 scripts/check_standalone.py` validates and reconstructs from frozen inputs using only the standard library. `python3 analysis/reproduce.py` reproduces the article analyses using NumPy, SciPy and Matplotlib. Neither regenerates the original LLM-assisted annotation execution. [Annotation provenance](provenance/METHODS.md) distinguishes agent readings, author oversight and individually verified decisions. [Analysis methods](analysis/METHODS.md) define filters, denominators, clustering and the separate seven-test and historical 15-test correction families.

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

