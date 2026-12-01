# Codebook

Version: v1.0.0. Status: frozen_for_author_review.

## Current corpus membership

Author decision, 30 November 2026: 762 active items (272 Elements / 490 other mathematics); 805 stored records. The separate 30 temporary holds and 13 additional unavailable-title exclusions remain preserved outside active membership. All active items have accepted full transcriptions. Original extension inputs preserve dated historical populations; semantic exports omit excluded unassessed placeholders and adapter extents are recalculated on current active membership. Earlier numerical extension summaries below describe their original study populations, not current corpus counts. Decision: scripts/inputs/full_transcription_corpus_exclusions_2026-11-30.json.

## Layers and keys

Historical evidence comprises bibliographic metadata in `items.csv`, source-copy records and media/transcriptions. Researcher interpretation comprises segments, annotations, entity identifications, and relationships. `bibliographic_category` is an interpretation stored with the item metadata for convenience.

`scripts/inputs/item_merges.json` preserves former-to-canonical identifiers and the author-approved duplicate decisions; these are correction provenance, not additional item records. `item_id` identifies the neutral research unit throughout. Each item has one title-page record. Multiple source copies are recorded in `title_page_sources.csv`; they are witnesses/access sources, not additional items. Person and place identifiers represent literal frozen metadata labels, not completed authority disambiguation.

## Missing values and evidence

Empty CSV cells are missing. Explicit yes/no/unknown decisions are distinct from a missing annotation. Retained false markers describe the retained classification, not demonstrated historical absence. `retained_unverified` does not claim a new human review. `unreviewed` marks imported person relationships awaiting disambiguation. Historical annotation evidence links identify reproducible lexical triggers under the recovered rules. New tp_ annotations instead contain documented source readings under the author-approved scheme, with literal wording links where aligned; image-only readings remain explicit in their source record. Philological and symbolic methods are active under approved-2; category-specific assessed denominators and uncertainty are required, and unreviewed methods remain unassessed. Source-based contributor roles and inclusion rationales have their own methods and references. No cross-item or merely nearby segment is used as evidence.

## Recovered historical rules

The June chat 'Reassess title page trends' preserves the exact Python predicates for the 11 exported claim markers, 26 granular social markers, and the earlier broad religious marker. Their replay reproduces all 30,856 retained representative-level decisions checked, including historical records subsequently merged as aliases. Some historical feature values were aggregated at representative/reprint-group level and differ from the own-item segments; disagreements are identified in annotation notes and scripts/inputs/recovered/replay_audit.json. Retained decisions are not silently replaced by own-item replays.

The recovered eight-way assignments reproduce the 78-item historical heuristic. It searched metadata and subject labels as well as title-page text, with later keyword matches overriding earlier ones. Its original note explicitly calls the scheme provisional. Narrow categories such as brevity, philological restoration, symbolic/algebraic method and institutional audience remain distinct; the broad recovered markers do not automatically populate them. Operational rules can be much broader than their interpretive labels: canonical identity includes generic geometry/principles terms; translation includes language names; named_private_patron means any dedication; the legacy Jesuit union can match non-Jesuit religious wording.

## Scoped Euclid-use extension

Nine additional overlapping functions use the euclid_use_ prefix, separately from the 23-category tp_ core scheme. They apply only to the 52 active other-mathematical items explicitly naming Euclid under the existing verified-leaf policy. The extension records authority, foundation, methodological model, extraction/incorporation, practical foundation, reorganization, correction/contestation, interpretation and accompanying work. Missing rows outside that subset are not negative findings. Agent readings are in scripts/inputs/euclid_use_review_2026-11-23.json; definitions, boundaries and subtypes are in scripts/inputs/euclid_use_scheme_2026-11-23.json and the review input. Literal wording has offsets and evidence links where aligned; previous image-only evidence remains explicitly referenced. No new image inspection or independent human double coding is claimed. The functions overlap; uncertainty is separate from negative findings. Authority is not inferred from a bare name. Accompanying work distinguishes attributed works from separately identified derived treatments. The author requested the scheme; substantive item-level and manuscript review remains pending.

## Adapter explanatory role

Historical extension scope before 30 November 2026: The author-requested tp_adapter_explanatory_role extension assesses only the 278 active metadata-defined Elements items, counting retained reprints separately and excluding temporary holds. Full semantic readings of all 272 available accepted own-item transcriptions give 78 yes, 184 no and 10 uncertain; six absent/unusable witnesses remain unassessed. Presence is 78/262 = 29.8% of definite decisions, 78/272 = 28.7% of assessed transcriptions and 78/278 = 28.1% of all active Elements items. The category records explanation, exposition, commentary, scholia, explanatory notes/examples, a targeted explanatory aid or dialogic exposition expressly associated with an early modern adapter’s presentation. It includes explicitly credited early modern source adapters while distinguishing them from later translators/abridgers; it does not assert originality. Translation, proof, generic ease, visual illustration and ancient/medieval commentary alone are insufficient. Positive explanation targets are Elements 69, other Euclidean works four, accompanying mathematical material two and other selected material three. These are targets on selected leaves within the fixed Elements population, not new corpus classifications. Ten uncertainties concern attribution or interpretation versus translation. This is not a frequency count of explain verbs. Definitions, exact request, full-transcription readings, credited contributors, expression types, targets, rationales, literal spans/Unicode offsets, transcription hashes and prior witnesses are bundled in scripts/inputs/adapter_explanatory_role_scheme_2026-11-29.json and adapter_explanatory_role_review_2026-11-29.json. No new images, sources, transcriptions, metadata or prior classifications; no assignments to other-mathematical or held items. The original 23-category core remains unchanged. Agent item interpretations and manuscript use await author review.

## Scoped Elements book-coverage feature

Historical extension scope before 30 November 2026: The author-requested Clavius extension populates the existing has_clavius_reference category for 278 active Elements items: 13 explicit named references, 259 negative findings and six absent/unusable title texts unassessed. Own editions and collected works count in this broad definition. Cities: Rome 5, Cologne 3, Frankfurt 2, Graz 1, Amsterdam 1, Mainz 1. The author confirmed two Rome 1629 citation keys refer to one item. A separate tp_clavius_source_following category records six explicit source-use claims (266 no, six unassessed), distinguishing collation, abridgment and Amsterdam’s appended-sixteenth-book translation. Positive references have evidence-backed author_presenter (seven own-author titles) or source_author (six source-use titles) relationships to the existing Christopher Clavius person. Exact wording, offsets, text hashes, prior witnesses, subtypes, author request/clarifications and screening methods are bundled in scripts/inputs/clavius_following_scheme_2026-11-25.json and clavius_following_review_2026-11-25.json. All 272 accepted own-item texts were screened and 13 name candidates read in context, with prior semantic records checked for additional evidence. No fresh image inspection, transcription or corpus expansion; individual agent interpretations and manuscript use await author review. No broad-reference assignments are exported outside active Elements.

Historical extension scope before 30 November 2026: The author-requested Commandino extension populates has_commandino_reference over 278 active Elements items, using the same broad named-reference policy as Clavius: nine yes, 263 no, six unassessed. Cities: Pesaro 3 (1572 and two distinct 1619 items), London 2 (1620, 1661), Naples 2 (1679, 1702), Urbino 1 (1575), Oxford 1 (1701). London_1661 concerns an advertised accompanying Divisions treatise, not an assertion that its Elements text follows Commandino. References include own translation/commentary, commissioned/revised vernacularization and source-version claims. Each positive has literal evidence, Unicode offsets, text hash, prior witness and an evidence-backed relationship to the existing Federico Commandino person (four author_presenter, four source_author, one editor). Definitions, author request, screening method, subtypes and readings are in scripts/inputs/commandino_reference_scheme_2026-11-25.json and commandino_reference_review_2026-11-25.json. No new image inspection, transcription, corpus membership change or assignment outside active Elements. Individual agent interpretations and manuscript wording await author review.

Historical extension scope before 30 November 2026: The author-requested adapter_profile_print_extent category covers the 278 active Elements items. After explicit author adapter assignments, 120 complete metadata profiles cover all 278 items, including joint profiles and one scoped unidentified Basel Boethius 1546/1570 group. Josias Rihel (?) is assigned to Strasbourg 1538 and 1559. Only the Rome_1629 joint adapters Christopher Clavius and Christoph Grienberger are assigned to s.l_1650; its printing place, date, selected title evidence and all title-page semantic readings are preserved. Counts for one city, multiple cities/one region, exactly two regions, three-plus regions and unassessed full extent are respectively 89/141, 15/56, 14/65, 1/13 and 1/3 profiles/items. The last profile includes Rome_1629 and Rome_1655 with known Rome places and s.l_1650 with unknown place; no location is inferred for s.l_1650. The original missing-profile inventory and author adjustments remain traceable. Author decisions are in scripts/inputs/adapter_profile_decisions_2026-11-26.json, fixed 56-place/eight-region analytical mapping in adapter_geography_scheme_2026-11-26.json, and all profile/item inventories in adapter_geography_review_2026-11-26.json. These study regions are neither modern countries nor dated sovereignties. No new source witness, identity disambiguation, corpus membership change or title-page semantic inheritance; agent-authored regional assignments remain reviewable.

Historical extension scope before 30 November 2026: A separate author-requested adapter_person_print_extents extension pools existing adapter person_id associations across joint profiles for the same 278 active Elements items. It records a canonical JSON person-ID-to-extent mapping per item, using the unchanged fixed study regions and full-extent rules. There are 125 recorded name identities plus the one explicitly unidentified Basel group (126 adapter entities), 315 adapter-item associations and 278 distinct items. Counts by one city / several cities in one region / two regions / three-plus regions / unassessed full extent are 91/144/135, 16/62/59, 15/70/60, 2/24/24 and 2/15/11 (entities / associations / distinct items). Distinct items are deduplicated within rows but rows overlap: 289 row memberships over 278 items. Tacquet pools the joint Cambridge attribution and spans three regions; Dechales has 16 associated items. Clavius and Grienberger have incomplete full extent because s.l_1650’s place is unknown; no location is inferred. Mapping coverage 278/278 means recorded associations, not full geographical assessment for every individual. Definitions, exact inventories, task context and methods are in scripts/inputs/adapter_person_geography_scheme_2026-11-26.json and adapter_person_geography_review_2026-11-26.json. This does not modify the separate joint-profile category, existing identities, relationships, places, source evidence, membership or title-page semantic readings. No new name disambiguation is claimed.

Historical extension scope before 30 November 2026: The author-requested tp_ancient_scholar_authority extension covers all 775 active items, including retained reprints and excluding fixed temporary holds. It records explicit praise, standards or demonstrative warrants, advertised reliance on ancient/Byzantine commentary or scholia, relevant attributed mathematical maxims/lineages, and named exemplars. Bare ancient names, work lists and Greek-language labels alone do not qualify. The author confirmed that advertised scholarly reliance counts. There are 80 yes, 673 no, nine uncertain and 13 unassessed decisions (Elements 55/213/4/6; other mathematics 25/460/5/7). Binary denominators are 753 overall, 268 Elements and 485 other mathematics. Full accepted-text screening is recorded separately from contextual candidate readings; 395 candidate cases received semantic contextual assessment and 367 negative findings arise from the comprehensive text screen. Four own-item visual warrants are explicitly reused from prior source records without new image inspection or invented offsets. Exact text evidence, hashes, prior witnesses, scope, exclusions, author request/clarification and per-item bases are bundled in scripts/inputs/ancient_authority_scheme_2026-11-27.json and ancient_authority_review_2026-11-27.json. No existing classification, metadata, membership, transcription or source witness changed. The original 23-category core remains intact; this is a separate extension. Agent interpretations and manuscript use remain for author review.

Historical extension scope before 30 November 2026: The separate tp_book_coverage_explicit feature assesses only the 278 active Elements items. It records title-leaf counts, numbered books or identified ranges actually advertised, independently of metadata elements_books and tp_selection. Full fifteen-book counts and numbered appended books qualify; volume numbers, proposition counts, unrelated books and generic all/remaining books do not. The author resolved the four initial interpretive ambiguities: Lyon_1557, Geneva_1610 and Uppsala_1642 are yes; Rome_1695 is no. Six absent/unusable title witnesses remain unassessed. Definitions and per-item evidence, offsets, hashes, prior witnesses and the author request are in scripts/inputs/book_coverage_scheme_2026-11-24.json and book_coverage_review_2026-11-24.json. No fresh image inspection or transcription was performed. No assignments are exported outside active Elements. This is a separate scoped extension, not an expansion of the original 23-category core review population.

## Transcriptions and segments

Imported transcription files concatenate title and imprint with a blank line and final newline. New visual transcriptions and copy-specific decisions are recorded in scripts/inputs/source_evidence.json. The separately recorded elements-dh commit 675d6cda51e876cf9610a685c7adf9a9f9e2a6bb supplies two recovered Girard title/imprint texts and exact source-copy deltas; see scripts/inputs/upstream_assistant_commit_675d6cd.json. Its two ProQuest images remain development evidence outside release media, and its English translations remain separately identified source data outside the release schema. Printed engraved title pages qualify even if a local filename says frontispiece; separate frontispieces and colophons are excluded. Long s and letter spacing are normalized only where the recorded method says so. Manuscript additions are excluded. On 22 November the author superseded the former handwritten-substitute decision for bib-174: it has no title page. The same author-confirmed absence applies to 70Q8M8 and OT231L. Together with s.l_1650 and the Book I opening of Venice_1482, these five remain bibliographic records excluded from title-page analysis. All other unverified cases remain explicit; a missing transcription does not mean no title page existed.

All retained items have an explicit source-comparison outcome in `title_pages.csv`, with methods, inspected image hashes, qualifications and additive corrections in `scripts/inputs/source_comparison.json`. Matched means visual title/work and available-imprint agreement, not exhaustive diplomatic proofreading or proof of the original physical copy. author_verified_text instead means complete EiP text verified by the author without local image inspection; these readings retain a text digest and an explicitly null image digest. The three Chinese editions were removed by author instruction on 23 November 2026; their prior readings remain in scripts/inputs/chinese_edition_exclusions_2026-11-23.json as historical provenance. The author selected volume1 for two retained multi-volume imports. Corrected marks documented changes to imported text. A remote witness may establish verification without a bundled image: its exact image URL, leaf identifier, hash, edition comparison and copy-specific rights are retained in the comparison record. Internet Archive scan leaf numbers refer to exact JP2 members, not an assumed equivalence with page-labelled JPEG downloads. Bounded searches of the initial 60 no-local-image records are in `scripts/inputs/source_search.json`; five witnesses were initially accepted. Later author verification of complete EiP texts is recorded separately in eip_author_text_verification_2026-11-22.json; current source outcomes distinguish it from image inspection. Conflicting records and placeholder/missing texts receive no distributed transcription, segments or title-page semantic classifications; their original imports remain in the frozen input snapshot. No-local-image texts remain available as explicitly unverified imports. The systematic numbered-image filename mismatch is documented without transferring another witness’s permissions. A general title or a specified volume title is analysed as one leaf; unseen additional volume titles are not combined with it.

A segment is a literal span of the distributed transcription, carrying an imported category assignment. Joined historical extractions are split at ` | `, then aligned conservatively after normalization of case, whitespace, compatibility ligatures/long s and line-wrap hyphenation. The original source substring and exact Unicode code-point offsets are exported. Ambiguous or unmatched extractions are omitted from segments and recorded in scripts/inputs/segmentation_audit.json; original values remain in the input snapshot. No reading order is inferred from feature columns. This verifies textual location, not semantic categorization or source-copy identity. Items without title text receive no title-page semantic annotations. The 26 Appendix A categories and three additional extraction categories are defined separately from their observed assignments. Empty categories do not imply assessed absence.

## Reproduction and counting

The package is restricted to dated items within 1482–1705. The frozen selected input has 845 records from 812 comparison representatives and 292 geography-source items. Current release data retain 805 items, with 762 comparison items including reprints, 272 Elements items and 272 Elements-geography items. Memberships overlap and must not be added. Explicit author scope decisions and duplicate merges are recorded in curation.json, item_merges.json, release_decisions_2026-11-22.json, release_followup_decisions_2026-11-22.json and bounded_duplicate_decisions_2026-11-22.json, and chinese_edition_exclusions_2026-11-23.json. All 14 nonmathematical historical witnesses, including Hardy-3 and Rome_1593, are excluded from the current release by author instruction; see nonmathematical_exclusions_2026-11-23.json. Venice_1491, 4ZSED7 and D40ZCO are other mathematical books. Frozen inputs and original copy records are preserved. item_merges.json resolves original duplicate identifiers during rebuilding without adding to denominators; canonical source readings are not inherited across distinct publications. Corrected or superseded readings remain in the decision audits. There is no complete preserved raw-to-matrix reconstruction; the bundled selected-input snapshot is the reproduction boundary.

Date filtering and quarter-century assignment use year_start. By author instruction, London_1680–81 is dated to 1680, Mainz_1611_1612 to 1611, and bib-248 to 1491; year_end equals year_start for these items, and their source dates are preserved in notes. Language capitalization is normalized and comma-separated languages are counted individually; multilingual items can contribute to several denominators. Firenze is normalized to Florence and Louvain to Leuven, with original labels preserved in item_places.place_as_recorded. Profiles group the complete literal author/editor string; they are not automatically individual-person counts or established textual lineages.

`reprint_of` imports the explicit related-item field from elements-dh's selected-studies metadata export. Where that field has no entry, an explicit two-member reprint cluster with both members included supplies an unambiguous related-item link; its cluster ID is recorded in notes. Larger or conflicting clusters do not generate arbitrary targets. Reciprocal and forward-date links record related items, not a demonstrated chronological genealogy. Only in-package targets are foreign-keyed; references to outside targets are preserved in item notes and the source snapshot. The retained historical representative mapping no longer filters current comparison membership: every active reprint is counted as an item, except the fixed 30-item temporary hold in temporary_corpus_hold_2026-11-23.json and the fixed 13-item full-transcription exclusion in full_transcription_corpus_exclusions_2026-11-30.json. Stored records on hold do not enter default corpus counts. Historical lexical decisions remain only where originally recorded; missing historical decisions are not filled from another edition. Current tp_ readings remain item-specific. The legacy in_comparison_1482_1705 and in_elements_representatives_1482_1705 identifiers now denote all retained comparison/Elements items. Duplicate removal requires matching year, publisher, adapter and printing place under item_counting_policy_2026-11-23.json; different places are distinct items. 1QQS64 is explicitly deleted by author instruction.

The reason included in 'Euclid in print' catalog is assigned from explicit origin_eip_csv membership in the imported corpus metadata. Absence of that provenance tag does not establish that an item is absent from the catalogue. Other inclusion rationales remain unassigned until documented. See the catalogue reference in README.md.

## Image rights

Rights are interpreted per source-copy row. Public-domain/no-copyright declarations and explicit CC BY 4.0 statements can qualify a matching local image for inclusion. Restrictive, qualified, unknown or absent statements are not automatically cleared. The selected permitted image is copied byte-for-byte in its original format. Other copies retain their source links and statements even when no image is distributed. Explicit new examinations and rights checks are recorded in source_evidence.json. The reproducible OCR coverage screen in source_screen.json is a triage aid, not visual verification or proof of source-copy alignment. Known wrong-work images and dedication leaves are excluded from title-page use with the reason retained on their source rows. Eleven replacement images supplied with the assistant findings were inspected and retained in the development review directory, without inferring permission to redistribute them in the release media. The additional supplied Venice_1491 image matches the already accepted image byte-for-byte. Five further images supplied on 22 November are preserved unchanged in the research repository’s agent-work/dataset-preparation/review-archive/research_assistant_2026-11-22/images/ (outside the dataset); source links, hashes, metadata replacements and outcomes are in research_assistant_completion_2026-11-22.json. No new image redistribution permission is inferred.

The author-requested credential_type_ extension adds six overlapping institution types only for the 312 active tp_institutional_credential=yes items (137 Elements / 175 other mathematics). The 1,872 decisions include eight uncertain type assignments across six items; 310 items have a definite type and TTORPR/XAFNOE remain unresolved. Academic/educational, learned/artistic society or academy, religious/ecclesiastical, court/sovereign or elite household, civic/public administration and military/naval are distinct labels. Positive counts are 139, 8, 124, 56, 38 and 13, respectively. Outside-scope absence is not a negative. Definitions, item-specific evidence, text hashes, prior witnesses, rationale, user requests and promotion are in scripts/inputs/credential_types_scheme_2026-11-26.json and credential_types_review_2026-11-26.json. Tables in results/credentials/ are rebuilt by scripts/credential_tables.py: presence percentages use yes/(yes+no), while type percentages use the fixed credential-positive denominators 137/175/312. Types overlap; the total row counts distinct positive title pages including unresolved types. Language is bibliographic metadata, with exclusive multilingual combinations. No original credential decision, metadata, membership, transcription or source witness changed; no new image inspection or person/institution authority reconstruction. Agent item-level and manuscript review remains pending.

## Tables and columns

## Article analysis and provenance boundary

The active corpus is 762 items (272 Elements / 490 other mathematics), within 805 stored records. Frozen classifications, transcriptions, records and dated reviews remain unchanged by publication analysis. `python3 analysis/reproduce.py` separately reproduces and checks article tables, counts and models from the released data. See analysis/README.md and analysis/METHODS.md for dependencies, category mappings, filters, denominators, complete adapter-ID-profile clustering and the separate seven-test and historical 15-test correction families.

Dataset reconstruction and validation are standard-library-only; article analysis requires NumPy, SciPy and Matplotlib. Neither regenerates the original LLM-assisted semantic annotation process. Agent review, author oversight and individually author-verified text/decisions are distinct; complete original execution context is not preserved. Historical keyword novelty is not a source-reviewed innovation census. See provenance/METHODS.md for extracted author resolutions and historical-only attachment references, and provenance/RIGHTS_REVIEW.md for source-level rights: author-confirmed EiP version 2 retains CC BY-NC 4.0; non-EiP texts are independently transcribed study contributions; BnF metadata has an Etalab basis; USTC metadata is retained by author decision with acknowledgement of the Universal Short Title Catalogue, University of St Andrews, without assigning it a licence or copyright status. Original research contributions are CC BY 4.0; code is MIT; third-party imports are not relicensed.

### items.csv

Included bibliographic items; item is a neutral research unit.

Primary key: `item_id`.

| Column | Definition |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `short_title` | Identifying title from frozen metadata or an explicit source-based correction in scripts/inputs/metadata_corrections.json; empty where still unknown. |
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

| Column | Definition |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `title_page_status` | printed or handwritten_substitute where established by source inspection/author decision; absent for an established missing title page; unverified otherwise. Unavailable text does not establish absence. |
| `source_comparison_status` | matched/corrected: visual title identity and available-imprint comparison, not a full diplomatic proofread or proof of original physical-copy provenance; conflicting: unresolved work/printing/page/text discrepancy, withheld from title-page analysis; author_verified_text: EiP text verified by the author without a local image inspection; no_local_image: imported text remains unverified; missing_transcription: no usable text; absent: established no separate title page. Details and inspected image hashes are in scripts/inputs/source_comparison.json. |
| `holding_institution` | Explicitly recorded holding institution; not inferred from a website domain. |
| `shelfmark` | Shelfmark/copy description as retained by the source metadata. |
| `source_url` | Source-copy access link as recorded; not a blanket catalogue provenance claim. |
| `facsimile_url` | Recorded facsimile access link; may equal source_url. |
| `image_path` | Package-relative path to the selected permitted image; original file format retained. |
| `transcription_path` | Package-relative UTF-8 transcription path, when title text is available. |
| `transcription_source` | Reference to the separately imported transcription snapshot. |
| `transcription_method` | Recorded transcription method; unknown when absent from the source. |
| `image_examined` | Documented researcher examination: yes/no/unknown. File existence does not establish examination. |
| `has_illustration` | yes/no for assessed illustration presence on the selected title leaf, including relevant scenes, portraits, instruments, solids and mathematical diagrams; excludes printer/publisher devices, generic frames, ornament, arms alone and bleed-through. image unavailable = no image in the audited gallery; blank = not assessed; unknown = assessed but unresolved. Gallery witness filenames, hashes, reasons and scope are in scripts/inputs/illustration_review_2026-11-23.json; image absence from the deposit does not imply image unavailability. |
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

| Column | Definition |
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

| Column | Definition |
|---|---|
| `segment_id` | Deterministic identifier for an item/category/transcription span; can change when the source text changes. |
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `segment_order` | Established reading order, if available; not inferred from feature-column order. |
| `category_id` | Identifier defined in classification_scheme.csv. |
| `text` | Literal substring of the distributed transcription. Historical joined phrases are split and only uniquely aligned spans are exported; semantic category remains unverified unless separately reviewed. |
| `start_offset` | Zero-based inclusive Unicode code-point offset in the distributed transcription; always supplied for exported spans. |
| `end_offset` | Zero-based exclusive offset in that transcription; Python Unicode code-point indexing. |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### annotations.csv

Historical interpretations, explicitly source-reviewed tp_ decisions, documented inclusion rationales, bibliographic geography, and analysis memberships; method and review_status distinguish their evidence.

Primary key: `annotation_id`.

| Column | Definition |
|---|---|
| `annotation_id` | Deterministic identifier for an item/category decision. |
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `category_id` | Identifier defined in classification_scheme.csv. |
| `value` | Category-specific value; explicit no differs from missing annotation or unknown. |
| `method` | How a decision was obtained: historical import/replay, explicit membership/author curation, source_reading_approved_scheme, source_reading, or catalogue_subject_provenance. Catalogue subject provenance is not visual title-page review. |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### annotation_evidence.csv

Historical lexical-trigger links and direct wording links for source-reviewed tp_ decisions. Methods and category namespaces distinguish computational triggers from semantic readings.

Primary key: `annotation_id`, `segment_id`.

| Column | Definition |
|---|---|
| `annotation_id` | Deterministic identifier for an item/category decision. |
| `segment_id` | Deterministic identifier for an item/category/transcription span; can change when the source text changes. |

### classification_scheme.csv

Segmentation, semantic, historical, bibliographic-geography and analysis-membership definitions.

Primary key: `category_id`.

| Column | Definition |
|---|---|
| `category_id` | Identifier defined in classification_scheme.csv. |
| `category_group` | segmentation, social_institutional, intellectual_positioning, mediating_acts, named_references, historical_categorization, source_reviewed, bibliographic_geography, or analysis_membership. |
| `annotation_performed` | yes = an assessment or literal segment is recorded in the distributed tables; not_documented = no such record (not proof annotation never occurred). An unassessed placeholder is not a performed decision. |
| `annotated_by` | Recoverable annotator, agent or computational process; uncertainty and mixed attribution are explicit. See annotation_provenance_reference. |
| `annotation_when` | Documented annotation date/period, or not recovered. Snapshot dates are explicitly distinguished from annotation dates; no file modification times are used. |
| `annotation_model` | Recovered or author-reported model identity, with attribution limits. Mixed phases and unknown models remain explicit; see provenance. Not the model writing this documentation. |
| `annotation_reasoning_effort` | Reported/recovered reasoning effort, with unknown earlier phases explicit; no inference from model identity. |
| `annotation_prompt_status` | recovered_task_request, partially_recovered, not_recovered, or not_documented. Recovery of a task request does not recover all context or follow-up decisions. |
| `annotation_prompt_reference` | Bundled exact user task request(s), with JSON Pointer where applicable. Blank when not recovered; scheme definitions and reconstructed procedures are not substituted for original prompts. |
| `annotation_provenance_reference` | Bundled provenance group recording attribution evidence, source references and recovery limitations. |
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

| Column | Definition |
|---|---|
| `person_id` | Stable identifier derived from a literal normalized bibliographic name. |
| `preferred_name` | Retained bibliographic person name or normalized printing-place name; author-approved Florence and Leuven aliases are applied. |
| `identification_note` | Identification basis and limits, where necessary. |

### item_persons.csv

Bibliographic person relationships and literal adapter-profile groupings.

Primary key: `item_id`, `person_id`, `relationship_type`.

| Column | Definition |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `person_id` | Stable identifier derived from a literal normalized bibliographic name. |
| `relationship_type` | adapter for imported author/editor associations, or a source-supported source_author, editor, author_presenter or method_originator role; printing_place for places. Role wording and evidence distinguish attested roles from unreviewed associations. |
| `name_as_recorded` | Name token retained from the bibliographic author/editor field. |
| `role_as_recorded` | Explicit historical role wording, only when supported; not inferred from a metadata association. |
| `adapter_profile_id` | Literal joint author/editor grouping identifier; not an established textual genealogy. |
| `adapter_profile_label` | Complete frozen author/editor string defining the literal grouping. |
| `evidence_segment_id` | Explicit supporting segment, when established; no heuristic evidence attribution. |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. |
| `review_status` | retained_unverified for historical interpretations; unreviewed for unassessed/imported associations; reviewed for a documented source reading, with reviewer, evidence and approval scope in source_reference. Not a claim of independent second-reader agreement. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

### places.csv

Distinct printing-place labels from frozen metadata.

Primary key: `place_id`.

| Column | Definition |
|---|---|
| `place_id` | Stable identifier for a distinct retained printing-place label. |
| `preferred_name` | Retained bibliographic person name or normalized printing-place name; author-approved Florence and Leuven aliases are applied. |
| `identification_note` | Identification basis and limits, where necessary. |

### item_places.csv

Printing places attributed to items in frozen metadata.

Primary key: `item_id`, `place_id`, `relationship_type`.

| Column | Definition |
|---|---|
| `item_id` | Stable item key, preserved verbatim from the research inputs. |
| `place_id` | Stable identifier for a distinct retained printing-place label. |
| `relationship_type` | adapter for imported author/editor associations, or a source-supported source_author, editor, author_presenter or method_originator role; printing_place for places. Role wording and evidence distinguish attested roles from unreviewed associations. |
| `place_as_recorded` | Printing-place token retained from frozen item metadata. |
| `source_reference` | Package-relative source snapshot reference, with a JSON Pointer after # where applicable. |
| `notes` | Source qualifications or factual processing notes; no editorial task placeholders. |

