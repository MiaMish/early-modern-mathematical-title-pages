#!/usr/bin/env python3
"""Build tabular resources from the bundled selected-input snapshot."""
import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
from annotation_provenance import describe as describe_annotations
from model import DESCRIPTIONS, ENUMS, FIELD_NOTES, FOREIGN, PRIMARY, TABLES
from historical_rules import evaluate, evidence_fields
from align_segments import locate
from euclid_use import load as load_euclid_use, REVIEW as EUCLID_USE_REVIEW
from book_coverage import add_scheme as add_book_coverage_scheme, add_readings as add_book_coverage_readings

from clavius_following import add_scheme as add_clavius_scheme, add_readings as add_clavius_readings, add_reference_readings as add_clavius_references

from commandino_reference import add_scheme as add_commandino_scheme, add_readings as add_commandino_readings

from adapter_geography import add_scheme as add_adapter_geography_scheme, add_readings as add_adapter_geography

from adapter_person_geography import add_scheme as add_adapter_person_scheme, add_readings as add_adapter_person_geography

from credential_types import add_scheme as add_credential_types_scheme, add_readings as add_credential_types_readings
from credential_tables import write as write_credential_tables
from ancient_authority import add_scheme as add_ancient_authority_scheme, add_readings as add_ancient_authority_readings
from adapter_explanatory_role import add_scheme as add_explanatory_role_scheme, add_readings as add_explanatory_role_readings

ROOT = Path(__file__).resolve().parents[1]
INPUT = "scripts/inputs/research_inputs.json"


def ident(prefix, *values):
    return prefix + "_" + hashlib.sha256(json.dumps(values, ensure_ascii=False).encode()).hexdigest()[:16]


def ref(section, key):
    escaped = key.replace("~", "~0").replace("/", "~1")
    return INPUT + "#/" + section + "/" + escaped


def clean(value):
    value = value.strip()
    return "" if value in {"-", "–", "—"} else value


def rights(statement):
    """Interpret the specific recorded copy, never another copy's permissions."""
    normalized = statement.strip().lower()
    urls = re.findall(r"https?://[^\s]+", statement)
    url = next((u for u in urls if "creativecommons.org" in u or "rightsstatements.org" in u), "")
    if normalized in {"public domain", "public domain mark", "public domain mark 1.0", "no copyright"}:
        return "permitted", url, "Explicit public-domain/no-copyright source-copy metadata."
    if "creativecommons.org/publicdomain/mark/1.0" in normalized and not any(s in normalized for s in ["google", "non-commercial", "unknown"]):
        return "permitted", url, "Explicit Public Domain Mark in source-copy metadata."
    if normalized == "cc by 4.0 (noscemus)":
        return "permitted", "https://creativecommons.org/licenses/by/4.0/", "Explicit CC BY 4.0 metadata; attribute NOSCEMUS and the linked source; file copied unchanged."
    if any(s in normalized for s in ["non-commercial", "commercial use", "noc-nc", "google", "proquest", "eebo"]):
        return "unclear", url, "Restricted or qualified source metadata; image not cleared for inclusion in this package."
    return "unclear", url, "No unambiguous redistribution permission recorded for this source copy."


FEATURE_MAP = {
    "base_content": "base_content", "content_description": "base_content_description",
    "editor_name": "adapter_attribution", "editor_description": "adapter_description",
    "dedicatee_name": "patronage_dedication", "edition_details": "item_statement",
    "bound_with_minimal": "bound_with_minimal", "bound_with": "bound_with",
    "references_to_euclid": "euclid_references", "educational_authorities_references": "other_educational_authorities",
    "description_of_euclid": "euclid_description", "origin_language": "explicit_source_language",
    "destination_language": "explicit_target_language", "action_verbs": "verbs", "audience": "intended_audience",
    "elements_designation": "elements_designation", "institutions": "institutions",
    "enriched_with": "enriched_with", "date_in_imprint": "date_in_imprint",
    "publisher_in_imprint": "publisher_in_imprint", "location_in_imprint": "place_in_imprint",
    "printing_privilege": "publishing_privileges",
}

CLAIMS = {
    "claim_canonical_textual_identity": ("Canonical textual identity", "Naming Euclid, the Elements, numbered books, or an authoritative textual corpus."),
    "claim_method_demonstration_order": ("Method, demonstration or order", "An advertised method, demonstration, or ordering of the mathematical material."),
    "claim_accessibility_clarity_pedagogy": ("Accessibility, clarity or pedagogy", "Advertised accessibility, clarity, ease, or pedagogical presentation."),
    "claim_utility_practice_application": ("Utility, practice or application", "Advertised usefulness, practical application, or professional operation."),
    "claim_correction_revision_accuracy": ("Correction, revision or accuracy", "Advertised correction, revision, or improvement of accuracy."),
    "claim_augmentation_enrichment_composition": ("Augmentation, enrichment or composition", "Advertised additions, enrichment, or composition with further material."),
    "claim_translation_vernacularization_transfer": ("Translation or linguistic transfer", "Advertised translation, vernacularization, or language transfer."),
    "claim_ancient_authority_restoration": ("Ancient authority or restoration", "Broad retained marker combining ancient textual authority and restoration; not a measure of philological restoration alone."),
    "claim_novelty_modernity_invention": ("Novelty, modernity or invention", "Advertised novelty, modernity, or invention."),
    "claim_visual_material_aids": ("Visual or material aids", "Advertised visual or material aids; does not establish illustration presence on the title page."),
    "claim_selection_extraction_abridgment": ("Selection, extraction or abridgment", "Advertised selection, extraction, abridgment, or contraction; not every expression of brevity."),
}


def orient_suspected_reprints(items, policy):
    """Orient retained candidate pairs by date, without inferring new genealogy."""
    by_id = {row['item_id']:row for row in items}
    pairs = {}
    for row in items:
        if row['suspected_reprint_of']:
            pair = tuple(sorted((row['item_id'],row['suspected_reprint_of'])))
            pairs.setdefault(pair, []).append([row['item_id'],row['suspected_reprint_of']])
        row['suspected_reprint_of'] = ''
    suppressed = {tuple(sorted(entry['item_ids'])):entry['reason'] for entry in policy['suppressed_pairs']}
    exceptions = {tuple(sorted((entry['item_id'],entry['earlier_item_id']))):entry for entry in policy.get('same_year_exceptions',[])}
    targets, decisions = {}, []
    for pair, original in sorted(pairs.items()):
        x,y = pair
        record = {'item_ids':list(pair),'original_directions':sorted(original)}
        if pair in suppressed:
            record.update(outcome='withheld', reason=suppressed[pair])
        elif by_id[x]['year_start']==by_id[y]['year_start']:
            if pair in exceptions:
                entry=exceptions[pair];later,earlier=entry['item_id'],entry['earlier_item_id']
                targets.setdefault(later,set()).add(earlier)
                record.update(outcome='author_confirmed_same_year_exception',item_id=later,earlier_item_id=earlier)
            else:
                scores={key:sum(bool(by_id[key][field]) for field in policy['same_year_completeness_fields']) for key in pair}
                preferred=min(pair,key=lambda key:(-scores[key],key))
                other=y if preferred==x else x
                targets.setdefault(other,set()).add(preferred)
                record.update(outcome='same_year_metadata_convention',item_id=other,earlier_item_id=preferred,
                              completeness_scores=scores,meaning='Direction chosen by metadata completeness, then item ID; no within-year chronology inferred.')
        else:
            later,earlier = (x,y) if int(by_id[x]['year_start'])>int(by_id[y]['year_start']) else (y,x)
            targets.setdefault(later,set()).add(earlier)
            record.update(outcome='oriented_later_to_earlier',item_id=later,earlier_item_id=earlier)
        decisions.append(record)
        if record['outcome'].startswith('withheld'):
            for key in pair:
                by_id[key]['notes'] += ' Retained relationship '+x+' / '+y+' not exported as suspected_reprint_of: '+record['reason']
    for key, candidates in sorted(targets.items()):
        if len(candidates)!=1:
            raise ValueError('Multiple suspected predecessor candidates need a source decision: '+key)
        target=next(iter(candidates));by_id[key]['suspected_reprint_of']=target
        by_id[key]['notes'] += ' Suspected reprint link oriented under the author-approved date rule; candidate relationship, not a verified textual genealogy.'
    return {'policy_reference':'scripts/inputs/reprint_relationship_policy_2026-11-22.json',
            'original_directed_links':sum(len(v) for v in pairs.values()),'candidate_pairs':len(pairs),
            'exported_links':len(targets),'decisions':decisions}


def build(args):
    snapshot = json.loads((ROOT / INPUT).read_text())
    release_path = ROOT / "scripts/inputs/release_freeze.json"
    release = json.loads(release_path.read_text()) if release_path.exists() else {}
    version = release.get("version", "0.7.0")
    release_status = release.get("status", "incomplete")
    curation = json.loads((ROOT / "scripts/inputs/curation.json").read_text())
    source_evidence = json.loads((ROOT / "scripts/inputs/source_evidence.json").read_text())
    comparison = json.loads((ROOT / "scripts/inputs/source_comparison.json").read_text())
    upstream = json.loads((ROOT / "scripts/inputs/upstream_assistant_commit_675d6cd.json").read_text())
    metadata_corrections = json.loads((ROOT / "scripts/inputs/metadata_corrections.json").read_text())["items"]
    adapter_overrides = json.loads((ROOT / "scripts/inputs/adapter_profile_decisions_2026-11-26.json").read_text())["item_overrides"]
    ustc_verification = json.loads((ROOT / "scripts/inputs/ustc_verification.json").read_text())["items"]
    approved_scheme = json.loads((ROOT / "scripts/inputs/approved_classification_scheme.json").read_text())
    semantic_review = json.loads((ROOT / "scripts/inputs/semantic_review.json").read_text())
    item_reviews = json.loads((ROOT / "scripts/inputs/item_reviews.json").read_text())
    euclid_use_scheme, euclid_use_review = load_euclid_use(ROOT)
    illustration_path = "scripts/inputs/illustration_review_2026-11-23.json"
    illustration_review = json.loads((ROOT / illustration_path).read_text())["items"]
    catalogue_inclusions = json.loads((ROOT / "scripts/inputs/catalogue_inclusion_reviews.json").read_text())
    merges = json.loads((ROOT / "scripts/inputs/item_merges.json").read_text())["merges"]
    aliases = {entry["alias_id"]: entry["item_id"] for entry in merges}
    exclusions = curation.get("excluded_items", {})
    active_keys = set(snapshot["items"]) - set(aliases) - set(exclusions)
    counting_policy_path = "scripts/inputs/item_counting_policy_2026-11-23.json"
    counting_policy = json.loads((ROOT / counting_policy_path).read_text())
    if counting_policy["comparison_unit"] != "retained_items_except_explicit_author_exclusions":
        raise ValueError("Unsupported item-counting policy")
    recovered_path = "scripts/inputs/recovered/"
    recovered = json.loads((ROOT / recovered_path / "rules.json").read_text())
    recovered_types = json.loads((ROOT / recovered_path / "euclid_reference_types.json").read_text())
    representative_features = json.loads((ROOT / recovered_path / "representative_features.json").read_text())
    previous_assets = json.loads((ROOT / "datapackage.json").read_text()).get("x-assets", []) if (ROOT / "datapackage.json").exists() else []
    tables = {name: [] for name in TABLES}
    scheme = tables["classification_scheme"]
    category_ids = set()

    def category(cid, group, label, definition, value_type="boolean", allowed=None, rule=None):
        if cid in category_ids:
            return
        category_ids.add(cid)
        scheme.append(dict(category_id=cid, category_group=group, label=label, definition=definition,
                           applies_to="segment" if group == "segmentation" else "item", value_type=value_type,
                           allowed_values=json.dumps(allowed if allowed is not None else (["yes", "no", "unknown"] if value_type == "boolean" else [])),
                           decision_rule=rule or "Import the literal decision from the retained analysis matrix. The full historical tagging algorithm was not preserved; this is a retained interpretation, not a new assessment."))

    for label, definition in snapshot["appendix_a"]:
        cid = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")
        if cid == "edition_statement":
            cid, label = "item_statement", "Item statement"
        definition = re.sub(r"\\(?:emph|textit)\{([^}]+)\}", r"\1", definition)
        category(cid, "segmentation", label, definition, "text", rule="Use the Appendix A definition, restricted to uniquely aligned literal title-page spans. Category assignments remain unverified retained interpretations. Overlapping categories are permitted; absent rows do not establish assessed absence. Bound With means advertised accompanying works, not demonstrated physical binding.")
    for cid, label, definition in [
        ("explicit_source_language", "Explicit source language", "Title-page wording naming the claimed source language; a specific component of Explicit Language References."),
        ("explicit_target_language", "Explicit target language", "Title-page wording naming the claimed target language; a specific component of Explicit Language References."),
        ("bound_with_minimal", "Minimal bound-with designation", "Retained extraction field naming additional bound-with material in minimal form."),
    ]:
        category(cid, "segmentation", label, definition, "text", rule="Use only uniquely aligned literal spans from the retained extraction. Source and target language concern advertised linguistic transfer, not bibliographic language. Bound-with fields describe advertised accompanying works, not verified physical binding or complete contents.")
    mediation = {"claim_method_demonstration_order", "claim_translation_vernacularization_transfer", "claim_correction_revision_accuracy", "claim_augmentation_enrichment_composition", "claim_selection_extraction_abridgment"}
    for cid, (label, definition) in CLAIMS.items():
        category(cid, "mediating_acts" if cid in mediation else "intellectual_positioning", label, definition)
    social_columns = sorted({c for row in snapshot["ecology"].values() for c in row if c.startswith(("aud_", "inst_", "role_", "pat_"))})
    prefixes = {"aud": "Intended audience", "inst": "Institutional reference", "role": "Adapter role", "pat": "Patronage"}
    for cid in social_columns:
        prefix, remainder = cid.split("_", 1)
        label = prefixes[prefix] + ": " + remainder.replace("_", " ")
        category(cid, "social_institutional", label, "Retained title-page marker for " + label.lower() + ". Keep audience, institutional reference, role, and patronage distinct.")
    category("jesuit_religious", "social_institutional", "Jesuit/religious wording", "Earlier retained broad religious marker used alongside inst_jesuit in the retained Jesuit analysis.")
    category("jesuit_marked", "social_institutional", "Legacy Jesuit/religious marker", "Union of inst_jesuit and jesuit_religious, reproducing the retained analysis. The recovered lexical rules can match non-Jesuit religious wording; this is not a reviewed census of Jesuit affiliation, authors or educational use.", rule="yes if either retained marker is True; no if both are False; unknown otherwise. Supporting links identify lexical triggers, not independently validated Jesuit identity.")
    category("euclid_or_elements", "named_references", "Euclid or Elements reference", "Retained marker for a title-page reference to Euclid or the Elements.")
    for cid, label, definition in [
        ("brevity", "Brevity", "An explicit intellectual priority of brevity; distinct from selection of content."),
        ("philological_restoration", "Philological restoration", "An explicit claim to recover or restore a textual tradition; narrower than ancient authority."),
        ("symbolic_method", "Symbolic method", "An explicit claim to employ symbolic notation or a symbolic method."),
        ("algebraic_method", "Algebraic method", "An explicit claim to employ algebraic reasoning or demonstrations."),
        ("institutional_audience", "Institutional audience", "An institution explicitly designated as an intended recipient or setting of use."),
        ("adapter_institutional_affiliation", "Adapter institutional affiliation", "An institutional affiliation explicitly attached to the adapter's credentials."),
    ]:
        category(cid, "social_institutional" if "institution" in cid else "intellectual_positioning", label, definition, rule="Assess and document the relevant title-page wording; no unsupported decisions are exported.")
    bridge_types = ["Other Euclid/Elements reference", "Mixed mathematical system with Euclidean geometry", "Euclidean practical geometry / measurement", "Selected Euclidean book/proposition extract", "New/reformed Elements-like geometry", "Visual/spatial arts using Euclidean geometry", "Applied Euclid as encyclopedic program", "Euclidean corpus beyond the Elements"]
    category("euclid_reference_type", "historical_categorization", "Type of non-Elements Euclid reference", "Recovered provisional eight-way heuristic for the 78 comparison reference items; not a documented human-reviewed typology.", "enum", bridge_types, "Recovered historical keyword rules search the case-table metadata, subject labels and title-page evidence; later matches override earlier matches. See scripts/inputs/recovered/rules.json, eight_way command. Assignments are retained_unverified; do not substitute the report's overlapping bridge-route scheme.")
    category("elements_inclusion_basis", "historical_categorization", "Elements inclusion basis", "Documented rationale for including an item as Elements, including exceptions to published catalogues.", "text", rule="For items tagged origin_eip_csv in the imported corpus metadata, record included in 'Euclid in print' catalog. Otherwise require a separately documented inclusion rationale; absence of the tag is not proof of absence from the catalogue.")
    for entry in approved_scheme["categories"]:
        clarifications = entry.get("clarifications", [])
        if isinstance(clarifications, str):
            clarifications = [clarifications]
        definition = entry["definition"] + " Exclusions: " + entry["exclusions"]
        if clarifications:
            definition += " Author clarifications: " + " ".join(clarifications)
        category("tp_" + entry["category_id"], "source_reviewed", entry["label"], definition, "enum", entry["allowed_values"],
                 entry.get("publication_policy", "Author-approved overlapping scheme; source-based item review in scripts/inputs/semantic_review.json. Missing assignments mean unassessed. No representative inheritance or keyword-only assignment."))
    for entry in euclid_use_scheme["categories"]:
        category(entry["category_id"], "source_reviewed", entry["label"],
                 entry["definition"] + " Exclusions: " + entry["exclusions"], "enum", entry["allowed_values"],
                 "Scoped overlapping agent reading under euclid-use-1. Only active other mathematical items explicitly naming Euclid are eligible. Outside-scope missing rows are not negatives. See scripts/inputs/euclid_use_review_2026-11-23.json; no representative inheritance or new image inspection.")
    add_explanatory_role_scheme(ROOT, category)
    add_ancient_authority_scheme(ROOT, category)
    add_credential_types_scheme(ROOT, category)
    add_book_coverage_scheme(ROOT, category)
    add_clavius_scheme(ROOT, category)
    add_commandino_scheme(ROOT, category)
    add_adapter_geography_scheme(ROOT, category)
    add_adapter_person_scheme(ROOT, category)
    category("reviewed_wording", "segmentation", "Source-reviewed wording", "Exact supporting wording for an approved item-level semantic interpretation.", "text", rule="Only literal spans from an identified, inspected matching title leaf; interpretation recorded separately.")
    category("contributor_role_wording", "segmentation", "Advertised contributor role wording", "Printed attribution or role wording; interpretation and limits recorded in item_reviews.json.", "text", rule="Visual reading of the identified title leaf, with exact transcription offsets; not external person authority disambiguation.")
    category("research_inclusion_rationale", "source_reviewed", "Research inclusion rationale", "Source-backed reason for retaining a mathematical research item, distinct from a final Elements/other category judgment.", "text", rule="Item-specific title reading in scripts/inputs/item_reviews.json; no catalogue-exception inference from an absent tag.")
    scope_labels = {
        "comparison_1482_1705": "Comparison items including reprints, 1482–1705",
        "elements_representatives_1482_1705": "Elements items including reprints, 1482–1705",
        "geography_1482_1705": "Elements print-geography items, 1482–1705",
    }
    for scope, label in scope_labels.items():
        category("in_" + scope, "analysis_membership", label, "Explicit membership in " + label.lower() + ".", rule="Current comparison includes every active mathematical corpus item, including reprints, except explicit temporary author holds, under scripts/inputs/item_counting_policy_2026-11-23.json. The Elements comparison subset includes every active Elements item. Historical representative category IDs remain for compatibility only. Geography includes every active Elements item. Explicit author removals and verified duplicate deletions define the retained set.")
    for entry in scheme:
        cid = entry["category_id"]
        if cid in recovered["rules"]:
            rule = recovered["rules"][cid]
            entry["decision_rule"] = "Recovered lexical rule: " + recovered_path + "rules.json#/rules/" + cid + ". Fields: " + ", ".join(rule["fields"]) + "; normalization: " + rule["normalization"] + "; patterns: " + json.dumps(rule["patterns"], ensure_ascii=False) + ". Reproduces historical representative-level decisions; not a human semantic review."
    for entry in scheme:
        if entry["category_id"] == "claim_canonical_textual_identity":
            entry["definition"] += " Operationally the historical rule also matches generic geometry and principles vocabulary; it is broader than explicit Euclid/book identity."
        if entry["category_id"] == "claim_translation_vernacularization_transfer":
            entry["definition"] += " The lexical rule can trigger on language names alone, without an explicit translation verb."
        if entry["category_id"] == "pat_named_private_patron":
            entry["definition"] = "Any nonempty normalized dedication/patronage field; the historical variable name does not establish private patronage."

    def annotation(key, cid, value, method, reference, reviewed="retained_unverified"):
        tables["annotations"].append(dict(annotation_id=ident("ann", key, cid), item_id=key, category_id=cid,
                                          value=value, method=method, source_reference=reference, review_status=reviewed, notes=""))

    format_map = {"2": "Folio", "4": "Quarto", "6": "Sexto", "8": "Octavo", "12": "Duodecimo", "16": "Sextodecimo", "18": "Octodecimo"}
    persons, places = {}, {}
    counts = defaultdict(int)
    for key, row in sorted(snapshot["items"].items()):
        if key not in active_keys:
            continue
        # Bibliographic identity corrections are explicit overlays, never edits
        # to the retained selected-input snapshot.
        base_decision = curation["item_decisions"].get(key, {})
        adapter_override = adapter_overrides.get(key, {})
        decision = {**base_decision, **adapter_override}
        if base_decision.get("metadata") or adapter_override.get("metadata"):
            decision["metadata"] = {**base_decision.get("metadata", {}), **adapter_override.get("metadata", {})}
        row = {**row, **decision.get("metadata", {})}
        dates = re.findall(r"\d{4}", row["year"])
        date_decision = curation["date_decisions"].get(key)
        if date_decision:
            dates = [str(date_decision["year"])]
        languages = list(dict.fromkeys(s.strip().capitalize() for s in row["language"].split(",") if s.strip()))
        notes = row["notes"].strip()
        merged_aliases = [alias for alias, target in aliases.items() if target == key]
        if merged_aliases:
            notes += " Merged duplicate identifier(s): " + ", ".join(merged_aliases) + "; author decision and witness in scripts/inputs/item_merges.json. Historical inputs preserved."
        representative = snapshot["representative_content"].get(key, {})
        is_elements = representative.get("is_metadata_elements_representative") == "True" if representative else key in snapshot["elements"]
        coverage = representative.get("elements_books", "") if is_elements and representative else snapshot["elements"].get(key, {}).get("elements_books", "")
        if "bibliographic_category" in decision:
            is_elements = decision["bibliographic_category"] == "Elements"
        if "elements_books" in decision:
            coverage = decision["elements_books"]
        if "languages" in decision:
            languages = decision["languages"]
        if decision.get("note"):
            notes = (notes + "\n" if notes else "") + decision["note"]
        metadata_correction = metadata_corrections.get(key, {})
        if metadata_correction:
            notes = (notes + "\n" if notes else "") + metadata_correction["note"] + " Source: " + metadata_correction["source_reference"]
        if date_decision:
            notes = (notes + "\n" if notes else "") + date_decision["note"]
        elif len(dates) > 1:
            notes = (notes + "\n" if notes else "") + "Recorded date: " + row["year"] + "; the source does not distinguish a publication span from date alternatives."
        related = decision.get("related_item", snapshot["related_items"].get(key, ""))
        if not related and "related_item" not in decision:
            pairs = [(cid, members) for cid, members in snapshot["reprint_pairs"].items() if key in members]
            candidates = {member for _, members in pairs for member in members if member != key}
            if len(candidates) == 1:
                related = next(iter(candidates))
                notes = (notes + "\n" if notes else "") + "Related-item link from explicit two-member reprint cluster " + ", ".join(cid for cid, _ in pairs) + "; no chronological direction implied."
        related = aliases.get(related, related)
        if related == key:
            related = ""
            notes += " Former reciprocal reprint link resolved to this same publication after duplicate merge; removed as a self-link."
        if related and related not in active_keys:
            notes = (notes + "\n" if notes else "") + "Source metadata records a related reprint item outside this dataset: " + related + "."
        tables["items"].append(dict(item_id=key, short_title=metadata_correction.get("short_title", clean(row["short_title"])), year_start=dates[0] if dates else "",
                                    year_end=dates[-1] if dates else "", ustc_id=decision.get("ustc_id", ustc_verification.get(key, {}).get("ustc_id", clean(row["ustc_id"]))),
                                    bibliographic_category=decision.get("bibliographic_category", "Elements" if is_elements else "other mathematical book"),
                                    format=metadata_correction.get("format", format_map.get(row["format"], "")), languages=", ".join(languages),
                                    elements_books=coverage, suspected_reprint_of=related if related in active_keys else "", notes=notes))
        for scope, members in snapshot["scope"].items():
            member = key in members or any(alias in members for alias in merged_aliases)
            if scope == "comparison_1482_1705":
                member = True
            if scope == "elements_representatives_1482_1705":
                member = is_elements
            if scope == "geography_1482_1705":
                member = is_elements
            if decision.get("exclude_from_analyses"):
                member = False
            reference = ref("scope", scope)
            method = "frozen_membership"
            if member != (key in members):
                method = "author_curation"
                reference = counting_policy_path if scope in {"comparison_1482_1705", "elements_representatives_1482_1705", "geography_1482_1705"} else "scripts/inputs/curation.json#/item_decisions/" + key.replace("~", "~0").replace("/", "~1")
            if decision.get("exclude_from_analyses"):
                method = "author_curation"
                reference = decision.get("corpus_exclusion_reference", decision.get("temporary_corpus_hold_reference", counting_policy_path))
            annotation(key, "in_" + scope, "yes" if member else "no", method, reference,
                       "reviewed" if method == "author_curation" else "retained_unverified")
        if is_elements and "origin_eip_csv" in snapshot["corpus_memberships"].get(key, []):
            annotation(key, "elements_inclusion_basis", "included in 'Euclid in print' catalog", "corpus_metadata", ref("corpus_memberships", key))
        if key in recovered_types:
            value = next(label for label in bridge_types if label.lower() == recovered_types[key]["value"].lower())
            annotation(key, "euclid_reference_type", value, "recovered_heuristic", recovered_path + "euclid_reference_types.json#/" + key)
        for cid, value in snapshot["ecology"].get(key, {}).items():
            annotation(key, cid, {"True": "yes", "False": "no"}.get(value, "unknown"), "retained_matrix", ref("ecology", key))
        if key in snapshot["ecology"]:
            markers = [snapshot["ecology"][key].get(c) for c in ["inst_jesuit", "jesuit_religious"]]
            value = "yes" if "True" in markers else "no" if markers == ["False", "False"] else "unknown"
            annotation(key, "jesuit_marked", value, "derived_union", ref("ecology", key))

        raw_people = row["author_or_editor"].strip()
        metadata_reference = "scripts/inputs/curation.json#/item_decisions/" + key if base_decision.get("metadata") else ref("items", key)
        adapter_reference = decision.get("adapter_decision_reference", metadata_reference)
        profile = ident("profile", raw_people) if raw_people else ""
        for name in dict.fromkeys(s.strip() for s in re.split(r"\s*(?:,|;|\band\b|\bet\b|&)\s*", raw_people) if s.strip()):
            pid = ident("person", unicodedata.normalize("NFC", name))
            identity_note = ("Literal source-corrected bibliographic name; authority disambiguation not established."
                             if "author_or_editor" in decision.get("metadata", {}) else
                             "Literal frozen bibliographic name; authority disambiguation not established.")
            if decision.get("adapter_decision_reference") and pid in persons:
                identity_note = persons[pid]["identification_note"]
            persons[pid] = dict(person_id=pid, preferred_name=name,
                                identification_note=decision.get("adapter_identity_note", identity_note))
            tables["item_persons"].append(dict(item_id=key, person_id=pid, relationship_type="adapter", name_as_recorded=name,
                                               role_as_recorded="", adapter_profile_id=profile, adapter_profile_label=raw_people,
                                               evidence_segment_id="", source_reference=adapter_reference, review_status="reviewed" if decision.get("adapter_decision_reference") else "unreviewed", notes=decision.get("adapter_relationship_note", "Bibliographic author/editor association; exact historical role not inferred.")))
        for name in dict.fromkeys(s.strip() for s in row["city"].split(",") if s.strip()):
            canonical_name = curation["place_aliases"].get(name, name)
            pid = ident("place", unicodedata.normalize("NFC", canonical_name))
            places[pid] = dict(place_id=pid, preferred_name=canonical_name, identification_note="Frozen printing-place name with author-approved aliases normalized; historical region assignments not inferred.")
            tables["item_places"].append(dict(item_id=key, place_id=pid, relationship_type="printing_place", place_as_recorded=name, source_reference=metadata_reference, notes=""))

    # Apply only the recorded commit deltas to copy rows in memory. Keep stable
    # package source IDs for revised rows and preserve the frozen input bytes.
    source_rows = [(row, ident("source", row), "") for row in snapshot["source_copies"]]
    for change in upstream["source_copy_changes"]:
        before, after = change["before"], change["after"]
        if before is None:
            source_rows.append((after, ident("source", after), change["source_reference"]))
            continue
        matches = [i for i, (row, _, _) in enumerate(source_rows) if row == before]
        if len(matches) != 1:
            raise ValueError("Upstream source delta does not uniquely match the frozen input: " + before["key"])
        index = matches[0]
        _, sid, _ = source_rows[index]
        if after is None:
            source_rows.pop(index)
        else:
            source_rows[index] = (after, sid, change["source_reference"])
    grouped_sources = defaultdict(list)
    for row, sid, upstream_reference in source_rows:
        key = aliases.get(row["key"], row["key"])
        if key not in active_keys:
            continue
        if any(x[0]["source_id"] == sid for x in grouped_sources[key]):
            continue
        status, url, basis = rights(row["copyright"])
        exported = dict(source_id=sid, item_id=key, source_url=row["scan"], facsimile_url=row["scan"], shelfmark=row["shelf_mark"],
                        volume=row["volume"], source_image_filename=row["title_page_img"], image_rights_statement=row["copyright"],
                        image_rights_url=url, image_redistribution_status=status, rights_basis=basis,
                        rights_checked_date=snapshot["snapshot_date"], notes=row["note"])
        if upstream_reference:
            exported["notes"] += " Source-copy metadata revised from elements-dh commit " + upstream["commit"] + "; audit: " + upstream_reference + ". A recorded licence statement alone does not establish inspection or matching-copy permission."
        if row["key"] in aliases:
            exported["notes"] += " Source row imported under merged alias " + row["key"] + "; original source_id and copy metadata retained."
        exclusion = source_evidence.get("source_image_exclusions", {}).get(row["title_page_img"])
        if exclusion:
            exported["notes"] = (exported["notes"] + " " if exported["notes"] else "") + "Local image excluded: " + exclusion
        reviewed = comparison["items"][key]
        if key in comparison.get("image_reassignments", {}) or reviewed["status"] == "conflicting":
            exported["notes"] += " Source comparison qualification: " + reviewed["notes"] + " Original metadata association retained for provenance; not accepted as verified title-page evidence."
        grouped_sources[key].append((exported, row["image_available"] and not exclusion))
        tables["title_page_sources"].append(exported)

    # Additive, copy-specific curation never overwrites the frozen snapshot.
    for key, decision in source_evidence["items"].items():
        if key not in active_keys:
            continue
        if "source_url" not in decision:
            continue
        sid = decision.get("source_id", ident("source", key, decision["source_url"]))
        existing = next((row for row in tables["title_page_sources"] if row["source_id"] == sid), None)
        if existing is None:
            existing = dict.fromkeys(TABLES["title_page_sources"], "")
            existing.update(source_id=sid, item_id=key, image_redistribution_status="unclear")
            tables["title_page_sources"].append(existing)
            grouped_sources[key].append((existing, False))
        for field in TABLES["title_page_sources"]:
            if field in decision:
                existing[field] = decision[field]
        existing["notes"] = decision["notes"]
        if "rights_basis" in decision:
            existing["rights_checked_date"] = source_evidence["review_date"]
            existing["notes"] += " Rights record: " + decision["rights_metadata_url"]

    segment_audit = []
    unavailable_text = set()

    for key in sorted(active_keys):
        decision = source_evidence["items"].get(key, {})
        review = comparison["items"][key]
        choices = sorted(grouped_sources[key], key=lambda pair: (
            not (pair[1] and pair[0]["image_redistribution_status"] == "permitted"), not pair[1], not bool(pair[0]["source_url"]), pair[0]["source_id"]))
        chosen, available = choices[0] if choices else ({}, False)
        if "source_url" in decision:
            sid = decision.get("source_id", ident("source", key, decision["source_url"]))
            chosen = next(row for row in tables["title_page_sources"] if row["source_id"] == sid)
            available = bool(decision.get("image_path"))
        # A visually matching filename does not transfer permissions or establish
        # the physical copy represented by a catalogue access URL.
        inspected = review.get("image_filename", "")
        if inspected:
            exact = next((pair for pair in grouped_sources[key]
                          if pair[0]["source_image_filename"] == inspected), None)
            if exact:
                chosen, available = exact
            else:
                available = False
        if key in comparison.get("image_reassignments", {}):
            available = False
        if review["status"] in {"conflicting", "absent"}:
            available = False
        if review.get("withhold_local_image"):
            available = False
        tp = {field: "" for field in TABLES["title_pages"]}
        tp.update(item_id=key, title_page_status="unverified", image_examined="unknown", has_illustration="", transcription_method="unknown",
                  transcription_rights_statement="unknown", image_redistribution_status="unclear")
        tp["source_comparison_status"] = review["status"]
        for field in ["shelfmark", "source_url", "facsimile_url", "image_rights_statement", "image_rights_url", "image_redistribution_status", "rights_basis", "rights_checked_date"]:
            if field in chosen:
                tp[field] = chosen[field]
        if chosen:
            tp["notes"] = "Selected image/access source: " + chosen["source_id"] + ". Item-level transcription has not been linked to a specific source copy."
            if "Local image excluded:" in chosen.get("notes", ""):
                tp["notes"] += " " + chosen["notes"]
        if decision.get("image_path"):
            relative = Path(decision["image_path"])
            if not (ROOT / relative).is_file():
                raise FileNotFoundError("Curated source image missing: " + str(relative))
            if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != decision["image_sha256"]:
                raise ValueError("Curated source image differs from the inspected file: " + key)
            tp["image_path"] = relative.as_posix()
            counts["images"] += 1
        elif available and chosen["image_redistribution_status"] == "permitted":
            filename = Path(chosen["source_image_filename"]).name
            relative = Path("sources/images") / (key + Path(filename).suffix.lower())
            destination = ROOT / relative
            if args.media_dir:
                original = args.media_dir / filename
                if not original.is_file():
                    raise FileNotFoundError(original)
                shutil.copyfile(original, destination)
            elif not destination.is_file():
                raise FileNotFoundError("Permitted media not bundled; supply --media-dir for initial import: " + filename)
            tp["image_path"] = relative.as_posix()
            counts["images"] += 1
        text = snapshot["transcriptions"].get(key, {})
        transcription = "\n\n".join(text[c] for c in ["title", "imprint"] if text.get(c, "").strip())
        has_title = bool(text.get("title", "").strip())
        if "transcription" in decision:
            transcription = decision["transcription"]
            has_title = True
            tp["transcription_source"] = "scripts/inputs/source_evidence.json#/items/" + key
            tp["transcription_rights_statement"] = "New visual transcription of public-domain printed text; research contribution licensed CC BY 4.0."
            tp["image_examined"] = "yes"
        for field in ["title_page_status", "holding_institution", "has_illustration", "transcription_method"]:
            if field in decision:
                tp[field] = decision[field]
        if decision:
            tp["notes"] = ("Selected image/access source: " + chosen["source_id"] + ". " if chosen else "") + decision["notes"]
        if decision.get("title_page_status") == "absent":
            has_title = False
            transcription = ""
            tp["image_path"] = ""
        if "transcription" in review:
            transcription = review["transcription"]
            has_title = bool(transcription.strip())
            tp["transcription_source"] = "scripts/inputs/source_comparison.json#/items/" + key
            tp["transcription_method"] = review.get("transcription_method", "Imported transcription with documented source-based corrections; not a complete diplomatic proofread.")
        witness = review.get("witness")
        if review["status"] in {"matched", "corrected", "conflicting"} and (inspected or decision.get("transcription") or witness):
            tp["image_examined"] = "yes"
        if review["status"] == "author_verified_text":
            tp["image_examined"] = "no"
            tp["transcription_method"] = "EiP title-page text verified by author; selected volume explicit; no new local image examination."
        if review["status"] in {"matched", "corrected", "author_verified_text"} and has_title:
            tp["title_page_status"] = decision.get("title_page_status", "printed")
        if review["status"] in {"conflicting", "missing_transcription", "absent"}:
            transcription = ""
            has_title = False
            tp["image_path"] = ""
        tp["notes"] += " Source comparison: " + review["notes"] + " Review record: scripts/inputs/source_comparison.json#/items/" + key + "."
        if inspected:
            tp["notes"] += " Inspected local image: " + inspected + "; SHA-256 " + review["image_sha256"] + "."
        if witness:
            tp["notes"] += " Inspected remote witness: " + witness["image_url"] + "; leaf: " + witness["leaf_reference"] + "; SHA-256 " + witness["image_sha256"] + ". Fetched witness bytes not redistributed; any separately bundled image has its own copy-specific curation."
        if key in comparison.get("image_reassignments", {}):
            tp["notes"] += " Corrected local image association; physical-copy origin and copy-specific redistribution permission are not established by this reassignment."
        if has_title:
            path = Path("sources/transcriptions") / (key + ".txt")
            (ROOT / path).write_text(transcription + "\n", encoding="utf-8")
            tp["transcription_path"] = path.as_posix()
            if not tp["transcription_source"]:
                tp["transcription_source"] = ref("transcriptions", key)
            counts["transcriptions"] += 1
        # Illustration review is separate from transcription/source verification.
        # It must not upgrade image_examined or source_comparison_status.
        if key in illustration_review:
            visual = illustration_review[key]
            tp["has_illustration"] = visual["has_illustration"]
            tp["notes"] += " Illustration review: " + illustration_path + "#/items/" + key + ". " + visual["rationale"]
        tables["title_pages"].append(tp)
        if not has_title:
            unavailable_text.add(key)
            tp["notes"] = (tp["notes"] + " " if tp["notes"] else "") + "No usable title transcription supplied; title-page segmentation and semantic classifications are unassessed."
        historical_features = {} if review.get("withhold_historical_classifications") else snapshot["features"].get(key, {})
        for feature, value in historical_features.items():
            if not value.strip():
                continue
            for phrase in dict.fromkeys(p.strip() for p in value.split(" | ") if p.strip()):
                span, status = locate(transcription, phrase) if has_title else (None, "no_title_text")
                segment_audit.append(dict(item_id=key, feature=feature, phrase=phrase, alignment=status))
                if span is None:
                    continue
                start, end = span
                literal = transcription[start:end]
                tables["segments"].append(dict(segment_id=ident("segment", key, feature, start, end), item_id=key,
                                               segment_order="", category_id=FEATURE_MAP[feature], text=literal,
                                               start_offset=start, end_offset=end, review_status="retained_unverified",
                                               source_reference=ref("features", key), notes="Literal span aligned to the distributed transcription; category assignment remains an unverified retained interpretation."))
    (ROOT / "scripts/inputs/segmentation_audit.json").write_text(json.dumps({
        "method": "Split retained feature values at literal ' | ' separators; align uniquely after case, whitespace, compatibility-character and line-wrap hyphen normalization. Export the original transcription substring with exact offsets. Ambiguous and unmatched extractions are not exported as segments. No reading order or semantic review is inferred.",
        "phrases": segment_audit}, ensure_ascii=False, indent=2) + "\n")
    # An unavailable title is unassessed, rather than a negative observation.
    unassessed = unavailable_text | {key for key in active_keys if comparison["items"][key].get("withhold_historical_classifications")}
    tables["annotations"] = [row for row in tables["annotations"] if row["item_id"] not in unassessed or row["category_id"].startswith("in_") or row["category_id"] == "elements_inclusion_basis"]
    tables["persons"] = sorted(persons.values(), key=lambda r: r["person_id"])
    tables["places"] = sorted(places.values(), key=lambda r: r["place_id"])
    segment_index = defaultdict(list)
    for row in tables["segments"]:
        segment_index[(row["item_id"], row["category_id"])].append(row)
    evidence = set()
    checked = 0
    item_disagreements = []
    for row in tables["annotations"]:
        cid, key = row["category_id"], row["item_id"]
        if cid not in recovered["rules"] or key not in representative_features:
            continue
        rule = recovered["rules"][cid]
        historical = evaluate(rule, representative_features[key])
        if historical != (row["value"] == "yes"):
            raise ValueError("Recovered rule differs from retained decision: " + key + "/" + cid)
        checked += 1
        own = snapshot["features"][key]
        if evaluate(rule, own) != historical:
            row["notes"] = "Historical rule used representative-level evidence that differs from this item's own extracted feature values; the item-level replay disagrees."
        if row["value"] == "yes":
            for field in evidence_fields(rule, own):
                for segment in segment_index[(key, FEATURE_MAP[field])]:
                    if evaluate(rule, {field: segment["text"]}):
                        evidence.add((row["annotation_id"], segment["segment_id"]))
    # The legacy union inherits only demonstrated lexical-trigger links from
    # its two component predicates, never a generic institutional segment.
    for key in snapshot["ecology"]:
        components = {ident("ann", key, cid) for cid in ["inst_jesuit", "jesuit_religious"]}
        evidence.update((ident("ann", key, "jesuit_marked"), segment) for annotation_id, segment in list(evidence) if annotation_id in components)
    tables["annotation_evidence"] = [dict(annotation_id=a, segment_id=s) for a, s in sorted(evidence)]
    full_checked = 0
    for key, fields in representative_features.items():
        for cid, rule in recovered["rules"].items():
            if cid in snapshot["ecology"].get(key, {}):
                if evaluate(rule, fields) != (snapshot["ecology"][key][cid] == "True"):
                    raise ValueError("Historical source replay differs: " + key + "/" + cid)
                if evaluate(rule, snapshot["features"][key]) != evaluate(rule, fields):
                    item_disagreements.append({"item_id": key, "category_id": cid,
                                               "retained_value": "yes" if evaluate(rule, fields) else "no",
                                               "own_item_value": "yes" if evaluate(rule, snapshot["features"][key]) else "no"})
                full_checked += 1
    audit = {"historical_predicates_checked": full_checked, "published_predicates_checked": checked, "historical_predicate_mismatches": 0,
             "own_item_disagreements": item_disagreements, "evidence_links": len(evidence),
             "evidence_meaning": "Recovered-rule lexical triggers in uniquely aligned literal transcription spans, with the original field restriction preserved; not a documented human semantic review or proof of source-copy identity."}
    (ROOT / recovered_path / "replay_audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n")
    # Approved source readings are additive and distinct from historical lexical
    # decisions. Only assessed items are populated; missing means unassessed.
    reviewed_evidence = set()
    page_index = {row["item_id"]: row for row in tables["title_pages"]}
    for key, reviewed in semantic_review["items"].items():
        page = page_index[key]
        if comparison["items"][key]["status"] not in {"matched", "corrected", "author_verified_text"}:
            raise ValueError("Semantic review lacks an accepted witness: " + key)
        text_path = ROOT / page["transcription_path"]
        if hashlib.sha256(text_path.read_bytes()).hexdigest() != reviewed["transcription_sha256"]:
            raise ValueError("Reviewed transcription changed: " + key)
        text = text_path.read_text()
        for cid, decision in reviewed["decisions"].items():
            reference = "scripts/inputs/semantic_review.json#/items/" + key + "/decisions/" + cid
            annotation(key, "tp_" + cid, decision["value"], "source_reading_approved_scheme", reference,
                       "unreviewed" if decision["value"] == "unassessed" else "reviewed")
            tables["annotations"][-1]["notes"] = decision["rationale"]
            wording = decision.get("evidence", {})
            if decision["value"] not in {"yes", "primary_work", "named_component", "foundational_reference", "polemical_reference"} or "start_offset" not in wording:
                continue
            start, end = wording["start_offset"], wording["end_offset"]
            if text[start:end] != wording["wording"]:
                raise ValueError("Reviewed evidence offset changed: " + key + "/" + cid)
            sid = ident("segment", key, "reviewed", cid, start, end)
            tables["segments"].append(dict(segment_id=sid, item_id=key, segment_order="", category_id="reviewed_wording", text=text[start:end], start_offset=start, end_offset=end, review_status="reviewed", source_reference=reference, notes="Source-backed interpretation under the author-approved scheme; see witness and rationale in the review input."))
            reviewed_evidence.add((ident("ann", key, "tp_" + cid), sid))
    # Author-requested functional extension; separate from the 23-category core.
    for key, reviewed in euclid_use_review["items"].items():
        text = (ROOT / page_index[key]["transcription_path"]).read_text()
        if hashlib.sha256(text.encode()).hexdigest() != reviewed["transcription_sha256"]:
            raise ValueError("Euclid-use transcription changed: " + key)
        for cid, decision in reviewed["decisions"].items():
            reference = EUCLID_USE_REVIEW + "#/items/" + key + "/decisions/" + cid
            annotation(key, cid, decision["value"], "agent_reading_euclid_use_1", reference, "reviewed")
            tables["annotations"][-1]["notes"] = decision["rationale"]
            wording = decision["evidence"]
            if "start_offset" not in wording:
                continue
            start, end = wording["start_offset"], wording["end_offset"]
            if text[start:end] != wording["wording"]:
                raise ValueError("Euclid-use evidence offset changed: " + key + "/" + cid)
            sid = ident("segment", key, "euclid-use-1", cid, start, end)
            tables["segments"].append(dict(segment_id=sid, item_id=key, segment_order="",
                category_id="reviewed_wording", text=text[start:end], start_offset=start, end_offset=end,
                review_status="reviewed", source_reference=reference,
                notes="Agent semantic reading from verified transcription; no new image inspection. Scope and prior witness in the extension input."))
            reviewed_evidence.add((ident("ann", key, cid), sid))
    add_explanatory_role_readings(ROOT, tables, annotation, ident, reviewed_evidence)
    add_ancient_authority_readings(ROOT, tables, annotation, ident, reviewed_evidence)
    add_credential_types_readings(ROOT, tables, annotation, ident, reviewed_evidence)
    add_book_coverage_readings(ROOT, tables, annotation, ident, reviewed_evidence)
    add_clavius_readings(ROOT, tables, annotation, ident, reviewed_evidence, persons)
    add_clavius_references(ROOT, tables, annotation, ident, reviewed_evidence, persons)
    add_commandino_readings(ROOT, tables, annotation, ident, reviewed_evidence, persons)
    for key, reviewed in item_reviews["items"].items():
        page = page_index[key]
        text_path = ROOT / page["transcription_path"]
        if hashlib.sha256(text_path.read_bytes()).hexdigest() != reviewed["transcription_sha256"]:
            raise ValueError("Person/inclusion review text changed: " + key)
        text = text_path.read_text()
        reference = "scripts/inputs/item_reviews.json#/items/" + key
        if reviewed.get("inclusion_rationale"):
            annotation(key, "research_inclusion_rationale", reviewed["inclusion_rationale"], "source_reading", reference, "reviewed")
            tables["annotations"][-1]["notes"] = (reviewed["inclusion_scope"] + " " + reviewed.get("bibliographic_category_review", "")).strip()
        for index, role in enumerate(reviewed["roles"]):
            start, end = role["start_offset"], role["end_offset"]
            if text[start:end] != role["role_as_recorded"]:
                raise ValueError("Person role wording changed: " + key)
            source = reference + "/roles/" + str(index)
            sid = ident("segment", key, "contributor_role", index, start, end)
            tables["segments"].append(dict(segment_id=sid, item_id=key, segment_order="", category_id="contributor_role_wording", text=text[start:end], start_offset=start, end_offset=end, review_status="reviewed", source_reference=source, notes=role["interpretation"]))
            pid = ident("person", unicodedata.normalize("NFC", role["preferred_name"]))
            persons.setdefault(pid, dict(person_id=pid, preferred_name=role["preferred_name"], identification_note="Printed title-leaf attribution; no external authority identity or cross-name equivalence inferred."))
            relation = next((row for row in tables["item_persons"] if row["item_id"] == key and row["person_id"] == pid and row["relationship_type"] == role["relationship_type"]), None)
            if relation is None:
                relation = dict.fromkeys(TABLES["item_persons"], "")
                relation.update(item_id=key, person_id=pid, relationship_type=role["relationship_type"], name_as_recorded=role["preferred_name"])
                tables["item_persons"].append(relation)
            relation.update(role_as_recorded=role["role_as_recorded"], evidence_segment_id=sid, source_reference=source, review_status="reviewed", notes=role["interpretation"] + " " + role["identity_scope"])
    tables["persons"] = sorted(persons.values(), key=lambda row: row["person_id"])
    add_adapter_geography(ROOT, tables, annotation)
    add_adapter_person_geography(ROOT, tables, annotation)
    for key, reviewed in catalogue_inclusions["items"].items():
        if key in item_reviews["items"]:
            continue
        annotation(key, "research_inclusion_rationale", reviewed["rationale"], "catalogue_subject_provenance", "scripts/inputs/catalogue_inclusion_reviews.json#/items/" + key, "reviewed")
        tables["annotations"][-1]["notes"] = reviewed["review_scope"]
    tables["annotation_evidence"].extend(dict(annotation_id=a, segment_id=s) for a, s in sorted(reviewed_evidence))
    used_media = {row[field] for row in tables["title_pages"] for field in ["image_path", "transcription_path"] if row[field]}
    for asset in previous_assets:
        relative = asset["path"]
        if relative.startswith(("sources/images/", "sources/transcriptions/")) and relative not in used_media:
            path = (ROOT / relative).resolve()
            if path.is_relative_to(ROOT / "sources") and path.is_file():
                path.unlink()
    # Retired release resources: alias mappings remain in item_merges.json; optional enrichment was not undertaken.
    for retired in ["item_aliases", "person_links", "regions", "place_regions"]:
        (ROOT / "data" / (retired + ".csv")).unlink(missing_ok=True)
    relationship_policy = json.loads((ROOT/'scripts/inputs/reprint_relationship_policy_2026-11-22.json').read_text())
    relationship_audit = orient_suspected_reprints(tables['items'],relationship_policy)
    (ROOT/'scripts/inputs/reprint_relationship_resolution.json').write_text(json.dumps(relationship_audit,ensure_ascii=False,indent=2)+'\n')
    annotation_metadata = describe_annotations(ROOT, tables)
    for entry in scheme:
        entry.update(annotation_metadata[entry["category_id"]])
    for name, fields in TABLES.items():
        rows = sorted(tables[name], key=lambda r: tuple(str(r.get(k, "")) for k in PRIMARY[name]))
        with (ROOT / "data" / (name + ".csv")).open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        counts[name] = len(rows)
    write_credential_tables(ROOT, tables)
    from audit_publication_provenance import main as index_publication_provenance
    index_publication_provenance()
    assets = []
    for folder in ["sources/images", "sources/transcriptions", "scripts/inputs", "LICENSES", "results/credentials", "analysis", "provenance", "results/article"]:
        for path in sorted((ROOT / folder).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                assets.append({"path": path.relative_to(ROOT).as_posix(), "bytes": path.stat().st_size, "hash": "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()})
    package = {
        "profile": "tabular-data-package", "name": "framing-communities-of-learning-title-pages",
        "title": release.get("title", "Framing Communities of Learning: Title Pages of Euclid’s Elements and Early Modern Mathematical Education — Companion Dataset"),
        "version": version, "description": "Layered companion research dataset restricted to 1482–1705, with documented author curation and separately identified primary-evidence imports.",
        "licenses": [{"name": "CC-BY-4.0", "path": "LICENSES/CC-BY-4.0.txt", "title": "Creative Commons Attribution 4.0 International"}],
        "x-code-license": {"name": "MIT", "path": "LICENSES/MIT.txt"},
        "x-rights-scope": "CC BY 4.0 covers the research team's data, documentation and classifications; MIT covers code. Third-party media and source material retain their separately recorded rights.",
        "x-status": release_status, "x-snapshot-date": snapshot["snapshot_date"],
        "x-provenance": "scripts/inputs/provenance.json", "x-assets": assets,
        "x-recovered-provenance": recovered_path + "provenance.json",
        "resources": [],
    }
    for name, fields in TABLES.items():
        path = ROOT / "data" / (name + ".csv")
        schema_fields = []
        for field in fields:
            numeric = field in {"year_start", "year_end", "segment_order", "start_offset", "end_offset", "coverage_items", "coverage_total"}
            spec = {"name": field, "type": "integer" if numeric else "date" if field == "rights_checked_date" else "string", "description": FIELD_NOTES[field]}
            constraints = {}
            if field in PRIMARY[name]:
                constraints["required"] = True
            if field in ENUMS:
                constraints["enum"] = ENUMS[field]
            if constraints:
                spec["constraints"] = constraints
            schema_fields.append(spec)
        package["resources"].append({"name": name, "path": "data/" + name + ".csv", "profile": "tabular-data-resource", "format": "csv", "encoding": "utf-8",
                                      "description": DESCRIPTIONS[name], "bytes": path.stat().st_size,
                                      "hash": "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest(),
                                      "x-row-count": counts[name], "x-status": release_status,
                                      "schema": {"fields": schema_fields, "missingValues": [""], "primaryKey": PRIMARY[name], "foreignKeys": FOREIGN[name]}})
    (ROOT / "datapackage.json").write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n")
    release_scope_counts = {cid: sum(a["category_id"] == cid and a["value"] == "yes" for a in tables["annotations"])
                            for cid in ["in_comparison_1482_1705", "in_elements_representatives_1482_1705", "in_geography_1482_1705"]}
    codebook = ["# Codebook", "", "Version: " + version + ". Status: " + release_status + ".", "",
                "## Current corpus membership", "",
                "Author decision, 30 November 2026: 762 active items (272 Elements / 490 other mathematics); 805 stored records. The separate 30 temporary holds and 13 additional unavailable-title exclusions remain preserved outside active membership. All active items have accepted full transcriptions. Original extension inputs preserve dated historical populations; semantic exports omit excluded unassessed placeholders and adapter extents are recalculated on current active membership. Earlier numerical extension summaries below describe their original study populations, not current corpus counts. Decision: scripts/inputs/full_transcription_corpus_exclusions_2026-11-30.json.", "",
                "## Layers and keys", "",
                "Historical evidence comprises bibliographic metadata in `items.csv`, source-copy records and media/transcriptions. Researcher interpretation comprises segments, annotations, entity identifications, and relationships. `bibliographic_category` is an interpretation stored with the item metadata for convenience.", "",
                "`scripts/inputs/item_merges.json` preserves former-to-canonical identifiers and the author-approved duplicate decisions; these are correction provenance, not additional item records. `item_id` identifies the neutral research unit throughout. Each item has one title-page record. Multiple source copies are recorded in `title_page_sources.csv`; they are witnesses/access sources, not additional items. Person and place identifiers represent literal frozen metadata labels, not completed authority disambiguation.", "",
                "## Missing values and evidence", "",
                "Empty CSV cells are missing. Explicit yes/no/unknown decisions are distinct from a missing annotation. Retained false markers describe the retained classification, not demonstrated historical absence. `retained_unverified` does not claim a new human review. `unreviewed` marks imported person relationships awaiting disambiguation. Historical annotation evidence links identify reproducible lexical triggers under the recovered rules. New tp_ annotations instead contain documented source readings under the author-approved scheme, with literal wording links where aligned; image-only readings remain explicit in their source record. Philological and symbolic methods are active under approved-2; category-specific assessed denominators and uncertainty are required, and unreviewed methods remain unassessed. Source-based contributor roles and inclusion rationales have their own methods and references. No cross-item or merely nearby segment is used as evidence.", "",
                "## Recovered historical rules", "",
                "The June chat 'Reassess title page trends' preserves the exact Python predicates for the 11 exported claim markers, 26 granular social markers, and the earlier broad religious marker. Their replay reproduces all 30,856 retained representative-level decisions checked, including historical records subsequently merged as aliases. Some historical feature values were aggregated at representative/reprint-group level and differ from the own-item segments; disagreements are identified in annotation notes and scripts/inputs/recovered/replay_audit.json. Retained decisions are not silently replaced by own-item replays.", "",
                "The recovered eight-way assignments reproduce the 78-item historical heuristic. It searched metadata and subject labels as well as title-page text, with later keyword matches overriding earlier ones. Its original note explicitly calls the scheme provisional. Narrow categories such as brevity, philological restoration, symbolic/algebraic method and institutional audience remain distinct; the broad recovered markers do not automatically populate them. Operational rules can be much broader than their interpretive labels: canonical identity includes generic geometry/principles terms; translation includes language names; named_private_patron means any dedication; the legacy Jesuit union can match non-Jesuit religious wording.", "",
                "## Scoped Euclid-use extension", "",
                "Nine additional overlapping functions use the euclid_use_ prefix, separately from the 23-category tp_ core scheme. They apply only to the 52 active other-mathematical items explicitly naming Euclid under the existing verified-leaf policy. The extension records authority, foundation, methodological model, extraction/incorporation, practical foundation, reorganization, correction/contestation, interpretation and accompanying work. Missing rows outside that subset are not negative findings. Agent readings are in scripts/inputs/euclid_use_review_2026-11-23.json; definitions, boundaries and subtypes are in scripts/inputs/euclid_use_scheme_2026-11-23.json and the review input. Literal wording has offsets and evidence links where aligned; previous image-only evidence remains explicitly referenced. No new image inspection or independent human double coding is claimed. The functions overlap; uncertainty is separate from negative findings. Authority is not inferred from a bare name. Accompanying work distinguishes attributed works from separately identified derived treatments. The author requested the scheme; substantive item-level and manuscript review remains pending.", "",
                "## Adapter explanatory role", "",
                'Historical extension scope before 30 November 2026: The author-requested tp_adapter_explanatory_role extension assesses only the 278 active metadata-defined Elements items, counting retained reprints separately and excluding temporary holds. Full semantic readings of all 272 available accepted own-item transcriptions give 78 yes, 184 no and 10 uncertain; six absent/unusable witnesses remain unassessed. Presence is 78/262 = 29.8% of definite decisions, 78/272 = 28.7% of assessed transcriptions and 78/278 = 28.1% of all active Elements items. The category records explanation, exposition, commentary, scholia, explanatory notes/examples, a targeted explanatory aid or dialogic exposition expressly associated with an early modern adapter’s presentation. It includes explicitly credited early modern source adapters while distinguishing them from later translators/abridgers; it does not assert originality. Translation, proof, generic ease, visual illustration and ancient/medieval commentary alone are insufficient. Positive explanation targets are Elements 69, other Euclidean works four, accompanying mathematical material two and other selected material three. These are targets on selected leaves within the fixed Elements population, not new corpus classifications. Ten uncertainties concern attribution or interpretation versus translation. This is not a frequency count of explain verbs. Definitions, exact request, full-transcription readings, credited contributors, expression types, targets, rationales, literal spans/Unicode offsets, transcription hashes and prior witnesses are bundled in scripts/inputs/adapter_explanatory_role_scheme_2026-11-29.json and adapter_explanatory_role_review_2026-11-29.json. No new images, sources, transcriptions, metadata or prior classifications; no assignments to other-mathematical or held items. The original 23-category core remains unchanged. Agent item interpretations and manuscript use await author review.', "",
                "## Scoped Elements book-coverage feature", "",
                'Historical extension scope before 30 November 2026: The author-requested Clavius extension populates the existing has_clavius_reference category for 278 active Elements items: 13 explicit named references, 259 negative findings and six absent/unusable title texts unassessed. Own editions and collected works count in this broad definition. Cities: Rome 5, Cologne 3, Frankfurt 2, Graz 1, Amsterdam 1, Mainz 1. The author confirmed two Rome 1629 citation keys refer to one item. A separate tp_clavius_source_following category records six explicit source-use claims (266 no, six unassessed), distinguishing collation, abridgment and Amsterdam’s appended-sixteenth-book translation. Positive references have evidence-backed author_presenter (seven own-author titles) or source_author (six source-use titles) relationships to the existing Christopher Clavius person. Exact wording, offsets, text hashes, prior witnesses, subtypes, author request/clarifications and screening methods are bundled in scripts/inputs/clavius_following_scheme_2026-11-25.json and clavius_following_review_2026-11-25.json. All 272 accepted own-item texts were screened and 13 name candidates read in context, with prior semantic records checked for additional evidence. No fresh image inspection, transcription or corpus expansion; individual agent interpretations and manuscript use await author review. No broad-reference assignments are exported outside active Elements.', "",
                'Historical extension scope before 30 November 2026: The author-requested Commandino extension populates has_commandino_reference over 278 active Elements items, using the same broad named-reference policy as Clavius: nine yes, 263 no, six unassessed. Cities: Pesaro 3 (1572 and two distinct 1619 items), London 2 (1620, 1661), Naples 2 (1679, 1702), Urbino 1 (1575), Oxford 1 (1701). London_1661 concerns an advertised accompanying Divisions treatise, not an assertion that its Elements text follows Commandino. References include own translation/commentary, commissioned/revised vernacularization and source-version claims. Each positive has literal evidence, Unicode offsets, text hash, prior witness and an evidence-backed relationship to the existing Federico Commandino person (four author_presenter, four source_author, one editor). Definitions, author request, screening method, subtypes and readings are in scripts/inputs/commandino_reference_scheme_2026-11-25.json and commandino_reference_review_2026-11-25.json. No new image inspection, transcription, corpus membership change or assignment outside active Elements. Individual agent interpretations and manuscript wording await author review.', "",
                'Historical extension scope before 30 November 2026: The author-requested adapter_profile_print_extent category covers the 278 active Elements items. After explicit author adapter assignments, 120 complete metadata profiles cover all 278 items, including joint profiles and one scoped unidentified Basel Boethius 1546/1570 group. Josias Rihel (?) is assigned to Strasbourg 1538 and 1559. Only the Rome_1629 joint adapters Christopher Clavius and Christoph Grienberger are assigned to s.l_1650; its printing place, date, selected title evidence and all title-page semantic readings are preserved. Counts for one city, multiple cities/one region, exactly two regions, three-plus regions and unassessed full extent are respectively 89/141, 15/56, 14/65, 1/13 and 1/3 profiles/items. The last profile includes Rome_1629 and Rome_1655 with known Rome places and s.l_1650 with unknown place; no location is inferred for s.l_1650. The original missing-profile inventory and author adjustments remain traceable. Author decisions are in scripts/inputs/adapter_profile_decisions_2026-11-26.json, fixed 56-place/eight-region analytical mapping in adapter_geography_scheme_2026-11-26.json, and all profile/item inventories in adapter_geography_review_2026-11-26.json. These study regions are neither modern countries nor dated sovereignties. No new source witness, identity disambiguation, corpus membership change or title-page semantic inheritance; agent-authored regional assignments remain reviewable.', "",
                'Historical extension scope before 30 November 2026: A separate author-requested adapter_person_print_extents extension pools existing adapter person_id associations across joint profiles for the same 278 active Elements items. It records a canonical JSON person-ID-to-extent mapping per item, using the unchanged fixed study regions and full-extent rules. There are 125 recorded name identities plus the one explicitly unidentified Basel group (126 adapter entities), 315 adapter-item associations and 278 distinct items. Counts by one city / several cities in one region / two regions / three-plus regions / unassessed full extent are 91/144/135, 16/62/59, 15/70/60, 2/24/24 and 2/15/11 (entities / associations / distinct items). Distinct items are deduplicated within rows but rows overlap: 289 row memberships over 278 items. Tacquet pools the joint Cambridge attribution and spans three regions; Dechales has 16 associated items. Clavius and Grienberger have incomplete full extent because s.l_1650’s place is unknown; no location is inferred. Mapping coverage 278/278 means recorded associations, not full geographical assessment for every individual. Definitions, exact inventories, task context and methods are in scripts/inputs/adapter_person_geography_scheme_2026-11-26.json and adapter_person_geography_review_2026-11-26.json. This does not modify the separate joint-profile category, existing identities, relationships, places, source evidence, membership or title-page semantic readings. No new name disambiguation is claimed.', "",
                'Historical extension scope before 30 November 2026: The author-requested tp_ancient_scholar_authority extension covers all 775 active items, including retained reprints and excluding fixed temporary holds. It records explicit praise, standards or demonstrative warrants, advertised reliance on ancient/Byzantine commentary or scholia, relevant attributed mathematical maxims/lineages, and named exemplars. Bare ancient names, work lists and Greek-language labels alone do not qualify. The author confirmed that advertised scholarly reliance counts. There are 80 yes, 673 no, nine uncertain and 13 unassessed decisions (Elements 55/213/4/6; other mathematics 25/460/5/7). Binary denominators are 753 overall, 268 Elements and 485 other mathematics. Full accepted-text screening is recorded separately from contextual candidate readings; 395 candidate cases received semantic contextual assessment and 367 negative findings arise from the comprehensive text screen. Four own-item visual warrants are explicitly reused from prior source records without new image inspection or invented offsets. Exact text evidence, hashes, prior witnesses, scope, exclusions, author request/clarification and per-item bases are bundled in scripts/inputs/ancient_authority_scheme_2026-11-27.json and ancient_authority_review_2026-11-27.json. No existing classification, metadata, membership, transcription or source witness changed. The original 23-category core remains intact; this is a separate extension. Agent interpretations and manuscript use remain for author review.', "",
                "Historical extension scope before 30 November 2026: The separate tp_book_coverage_explicit feature assesses only the 278 active Elements items. It records title-leaf counts, numbered books or identified ranges actually advertised, independently of metadata elements_books and tp_selection. Full fifteen-book counts and numbered appended books qualify; volume numbers, proposition counts, unrelated books and generic all/remaining books do not. The author resolved the four initial interpretive ambiguities: Lyon_1557, Geneva_1610 and Uppsala_1642 are yes; Rome_1695 is no. Six absent/unusable title witnesses remain unassessed. Definitions and per-item evidence, offsets, hashes, prior witnesses and the author request are in scripts/inputs/book_coverage_scheme_2026-11-24.json and book_coverage_review_2026-11-24.json. No fresh image inspection or transcription was performed. No assignments are exported outside active Elements. This is a separate scoped extension, not an expansion of the original 23-category core review population.", "",
                "## Transcriptions and segments", "",
                "Imported transcription files concatenate title and imprint with a blank line and final newline. New visual transcriptions and copy-specific decisions are recorded in scripts/inputs/source_evidence.json. The separately recorded elements-dh commit 675d6cda51e876cf9610a685c7adf9a9f9e2a6bb supplies two recovered Girard title/imprint texts and exact source-copy deltas; see scripts/inputs/upstream_assistant_commit_675d6cd.json. Its two ProQuest images remain development evidence outside release media, and its English translations remain separately identified source data outside the release schema. Printed engraved title pages qualify even if a local filename says frontispiece; separate frontispieces and colophons are excluded. Long s and letter spacing are normalized only where the recorded method says so. Manuscript additions are excluded. On 22 November the author superseded the former handwritten-substitute decision for bib-174: it has no title page. The same author-confirmed absence applies to 70Q8M8 and OT231L. Together with s.l_1650 and the Book I opening of Venice_1482, these five remain bibliographic records excluded from title-page analysis. All other unverified cases remain explicit; a missing transcription does not mean no title page existed.", "",
                "All retained items have an explicit source-comparison outcome in `title_pages.csv`, with methods, inspected image hashes, qualifications and additive corrections in `scripts/inputs/source_comparison.json`. Matched means visual title/work and available-imprint agreement, not exhaustive diplomatic proofreading or proof of the original physical copy. author_verified_text instead means complete EiP text verified by the author without local image inspection; these readings retain a text digest and an explicitly null image digest. The three Chinese editions were removed by author instruction on 23 November 2026; their prior readings remain in scripts/inputs/chinese_edition_exclusions_2026-11-23.json as historical provenance. The author selected volume1 for two retained multi-volume imports. Corrected marks documented changes to imported text. A remote witness may establish verification without a bundled image: its exact image URL, leaf identifier, hash, edition comparison and copy-specific rights are retained in the comparison record. Internet Archive scan leaf numbers refer to exact JP2 members, not an assumed equivalence with page-labelled JPEG downloads. Bounded searches of the initial 60 no-local-image records are in `scripts/inputs/source_search.json`; five witnesses were initially accepted. Later author verification of complete EiP texts is recorded separately in eip_author_text_verification_2026-11-22.json; current source outcomes distinguish it from image inspection. Conflicting records and placeholder/missing texts receive no distributed transcription, segments or title-page semantic classifications; their original imports remain in the frozen input snapshot. No-local-image texts remain available as explicitly unverified imports. The systematic numbered-image filename mismatch is documented without transferring another witness’s permissions. A general title or a specified volume title is analysed as one leaf; unseen additional volume titles are not combined with it.", "",
                "A segment is a literal span of the distributed transcription, carrying an imported category assignment. Joined historical extractions are split at ` | `, then aligned conservatively after normalization of case, whitespace, compatibility ligatures/long s and line-wrap hyphenation. The original source substring and exact Unicode code-point offsets are exported. Ambiguous or unmatched extractions are omitted from segments and recorded in scripts/inputs/segmentation_audit.json; original values remain in the input snapshot. No reading order is inferred from feature columns. This verifies textual location, not semantic categorization or source-copy identity. Items without title text receive no title-page semantic annotations. The 26 Appendix A categories and three additional extraction categories are defined separately from their observed assignments. Empty categories do not imply assessed absence.", "",
                "## Reproduction and counting", "",
                f"The package is restricted to dated items within 1482–1705. The frozen selected input has 845 records from 812 comparison representatives and 292 geography-source items. Current release data retain {counts['items']} items, with {release_scope_counts['in_comparison_1482_1705']} comparison items including reprints, {release_scope_counts['in_elements_representatives_1482_1705']} Elements items and {release_scope_counts['in_geography_1482_1705']} Elements-geography items. Memberships overlap and must not be added. Explicit author scope decisions and duplicate merges are recorded in curation.json, item_merges.json, release_decisions_2026-11-22.json, release_followup_decisions_2026-11-22.json and bounded_duplicate_decisions_2026-11-22.json, and chinese_edition_exclusions_2026-11-23.json. All 14 nonmathematical historical witnesses, including Hardy-3 and Rome_1593, are excluded from the current release by author instruction; see nonmathematical_exclusions_2026-11-23.json. Venice_1491, 4ZSED7 and D40ZCO are other mathematical books. Frozen inputs and original copy records are preserved. item_merges.json resolves original duplicate identifiers during rebuilding without adding to denominators; canonical source readings are not inherited across distinct publications. Corrected or superseded readings remain in the decision audits. There is no complete preserved raw-to-matrix reconstruction; the bundled selected-input snapshot is the reproduction boundary.", "",
                "Date filtering and quarter-century assignment use year_start. By author instruction, London_1680–81 is dated to 1680, Mainz_1611_1612 to 1611, and bib-248 to 1491; year_end equals year_start for these items, and their source dates are preserved in notes. Language capitalization is normalized and comma-separated languages are counted individually; multilingual items can contribute to several denominators. Firenze is normalized to Florence and Louvain to Leuven, with original labels preserved in item_places.place_as_recorded. Profiles group the complete literal author/editor string; they are not automatically individual-person counts or established textual lineages.", "",
                "`reprint_of` imports the explicit related-item field from elements-dh's selected-studies metadata export. Where that field has no entry, an explicit two-member reprint cluster with both members included supplies an unambiguous related-item link; its cluster ID is recorded in notes. Larger or conflicting clusters do not generate arbitrary targets. Reciprocal and forward-date links record related items, not a demonstrated chronological genealogy. Only in-package targets are foreign-keyed; references to outside targets are preserved in item notes and the source snapshot. The retained historical representative mapping no longer filters current comparison membership: every active reprint is counted as an item, except the fixed 30-item temporary hold in temporary_corpus_hold_2026-11-23.json and the fixed 13-item full-transcription exclusion in full_transcription_corpus_exclusions_2026-11-30.json. Stored records on hold do not enter default corpus counts. Historical lexical decisions remain only where originally recorded; missing historical decisions are not filled from another edition. Current tp_ readings remain item-specific. The legacy in_comparison_1482_1705 and in_elements_representatives_1482_1705 identifiers now denote all retained comparison/Elements items. Duplicate removal requires matching year, publisher, adapter and printing place under item_counting_policy_2026-11-23.json; different places are distinct items. 1QQS64 is explicitly deleted by author instruction.", "",
                "The reason included in 'Euclid in print' catalog is assigned from explicit origin_eip_csv membership in the imported corpus metadata. Absence of that provenance tag does not establish that an item is absent from the catalogue. Other inclusion rationales remain unassigned until documented. See the catalogue reference in README.md.", "",
                "## Image rights", "",
                "Rights are interpreted per source-copy row. Public-domain/no-copyright declarations and explicit CC BY 4.0 statements can qualify a matching local image for inclusion. Restrictive, qualified, unknown or absent statements are not automatically cleared. The selected permitted image is copied byte-for-byte in its original format. Other copies retain their source links and statements even when no image is distributed. Explicit new examinations and rights checks are recorded in source_evidence.json. The reproducible OCR coverage screen in source_screen.json is a triage aid, not visual verification or proof of source-copy alignment. Known wrong-work images and dedication leaves are excluded from title-page use with the reason retained on their source rows. Eleven replacement images supplied with the assistant findings were inspected and retained in the development review directory, without inferring permission to redistribute them in the release media. The additional supplied Venice_1491 image matches the already accepted image byte-for-byte. Five further images supplied on 22 November are preserved unchanged in the research repository’s agent-work/dataset-preparation/review-archive/research_assistant_2026-11-22/images/ (outside the dataset); source links, hashes, metadata replacements and outcomes are in research_assistant_completion_2026-11-22.json. No new image redistribution permission is inferred.", "",
                'The author-requested credential_type_ extension adds six overlapping institution types only for the 312 active tp_institutional_credential=yes items (137 Elements / 175 other mathematics). The 1,872 decisions include eight uncertain type assignments across six items; 310 items have a definite type and TTORPR/XAFNOE remain unresolved. Academic/educational, learned/artistic society or academy, religious/ecclesiastical, court/sovereign or elite household, civic/public administration and military/naval are distinct labels. Positive counts are 139, 8, 124, 56, 38 and 13, respectively. Outside-scope absence is not a negative. Definitions, item-specific evidence, text hashes, prior witnesses, rationale, user requests and promotion are in scripts/inputs/credential_types_scheme_2026-11-26.json and credential_types_review_2026-11-26.json. Tables in results/credentials/ are rebuilt by scripts/credential_tables.py: presence percentages use yes/(yes+no), while type percentages use the fixed credential-positive denominators 137/175/312. Types overlap; the total row counts distinct positive title pages including unresolved types. Language is bibliographic metadata, with exclusive multilingual combinations. No original credential decision, metadata, membership, transcription or source witness changed; no new image inspection or person/institution authority reconstruction. Agent item-level and manuscript review remains pending.', "",
                "## Tables and columns", ""]
    codebook.extend(["## Article analysis and provenance boundary", "",
        "The active corpus is 762 items (272 Elements / 490 other mathematics), within 805 stored records. Frozen classifications, transcriptions, records and dated reviews remain unchanged by publication analysis. `python3 analysis/reproduce.py` separately reproduces and checks article tables, counts and models from the released data. See analysis/README.md and analysis/METHODS.md for dependencies, category mappings, filters, denominators, complete adapter-ID-profile clustering and the separate seven-test and historical 15-test correction families.", "",
        "Dataset reconstruction and validation are standard-library-only; article analysis requires NumPy, SciPy and Matplotlib. Neither regenerates the original LLM-assisted semantic annotation process. Agent review, author oversight and individually author-verified text/decisions are distinct; complete original execution context is not preserved. Historical keyword novelty is not a source-reviewed innovation census. See provenance/METHODS.md for extracted author resolutions and historical-only attachment references, and provenance/RIGHTS_REVIEW.md for source-level rights: author-confirmed EiP version 2 retains CC BY-NC 4.0; non-EiP texts are independently transcribed study contributions; BnF metadata has an Etalab basis; USTC metadata is retained by author decision with acknowledgement of the Universal Short Title Catalogue, University of St Andrews, without assigning it a licence or copyright status. Original research contributions are CC BY 4.0; code is MIT; third-party imports are not relicensed.", ""])
    for name, fields in TABLES.items():
        codebook.extend(["### " + name + ".csv", "", DESCRIPTIONS[name], "", "Primary key: " + ", ".join("`" + k + "`" for k in PRIMARY[name]) + ".", "", "| Column | Definition |", "|---|---|"])
        for field in fields:
            codebook.append("| `" + field + "` | " + FIELD_NOTES[field].replace("|", "\\|") + " |")
        codebook.append("")
    (ROOT / "CODEBOOK.md").write_text("\n".join(codebook) + "\n")
    print(json.dumps(dict(counts), sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--media-dir", type=Path, help="Original image store, used only for initial byte-for-byte permitted-image import.")
    build(parser.parse_args())
