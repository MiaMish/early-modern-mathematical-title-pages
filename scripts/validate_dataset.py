#!/usr/bin/env python3
"""Validate schemas, relationships, evidence offsets, assets and memberships."""
import csv
import datetime
import hashlib
import json
from corpus_membership import excluded_ids
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from annotation_provenance import FIELDS as ANNOTATION_FIELDS, describe as describe_annotations
from model import ENUMS, FOREIGN, PRIMARY, TABLES
from historical_rules import evaluate, evidence_fields, eight_way
from euclid_use import validate as validate_euclid_use
from book_coverage import CID as BOOK_COVERAGE_CID, validate as validate_book_coverage
from clavius_following import CID as CLAVIUS_CID, validate as validate_clavius_following, validate_reference as validate_clavius_reference

from commandino_reference import validate as validate_commandino_reference

from adapter_geography import CID as ADAPTER_GEOGRAPHY_CID, validate as validate_adapter_geography

from adapter_person_geography import CID as ADAPTER_PERSON_CID, validate as validate_adapter_person_geography

from credential_types import validate as validate_credential_types, PREFIX as CREDENTIAL_TYPES_PREFIX
from credential_tables import validate as validate_credential_tables
from ancient_authority import CID as ANCIENT_AUTHORITY_CID, validate as validate_ancient_authority
from adapter_explanatory_role import CID as EXPLANATORY_ROLE_CID, validate as validate_explanatory_role

ROOT = Path(__file__).resolve().parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def local_path(value):
    path = (ROOT / value).resolve()
    require(path.is_relative_to(ROOT), "Path escapes package: " + value)
    return path


def main():
    package = json.loads((ROOT / "datapackage.json").read_text())
    resources = {r["name"]: r for r in package["resources"]}
    require(set(resources) == set(TABLES), "Unexpected or missing data resources")
    data = {}
    indexes = {}
    for name, fields in TABLES.items():
        path = ROOT / "data" / (name + ".csv")
        with path.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            require(reader.fieldnames == fields, name + ": header differs from schema")
            rows = list(reader)
        keys = set()
        for row in rows:
            require(set(row) == set(fields) and None not in row.values(), name + ": malformed CSV row")
            pk = tuple(row[field] for field in PRIMARY[name])
            require(all(pk), name + ": empty primary key")
            require(pk not in keys, name + ": duplicate primary key " + str(pk))
            keys.add(pk)
            for field, value in row.items():
                if not value:
                    continue
                if field in ENUMS:
                    require(value in ENUMS[field], name + ": invalid " + field + "=" + value)
                if field in {"year_start", "year_end", "segment_order", "start_offset", "end_offset", "coverage_items", "coverage_total"}:
                    require(value.isdigit(), name + ": invalid integer " + value)
                if field == "rights_checked_date":
                    datetime.date.fromisoformat(value)
        data[name] = rows
        indexes[name] = {field: {r[field] for r in rows} for field in fields}
        resource = resources[name]
        require(resource["x-row-count"] == len(rows), name + ": incorrect row count")
        require(resource["hash"] == "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest(), name + ": hash mismatch")
        require(resource["bytes"] == path.stat().st_size, name + ": size mismatch")
        require([r["name"] for r in resource["schema"]["fields"]] == fields, name + ": descriptor schema mismatch")
        require(resource["schema"]["foreignKeys"] == FOREIGN[name], name + ": descriptor foreign keys mismatch")
    for name, links in FOREIGN.items():
        for link in links:
            field = link["fields"][0]
            target = link["reference"]
            values = indexes[target["resource"]][target["fields"][0]]
            for row in data[name]:
                require(not row[field] or row[field] in values, name + ": broken foreign key " + field + "=" + row[field])
    schemes = {r["category_id"]: r for r in data["classification_scheme"]}
    expected_annotation_metadata = describe_annotations(ROOT, data)
    for category in schemes.values():
        require({f: category[f] for f in ANNOTATION_FIELDS} == expected_annotation_metadata[category["category_id"]],
                "Incorrect annotation provenance/coverage: " + category["category_id"])
        for field in ("annotation_prompt_reference", "annotation_provenance_reference"):
            reference = category[field]
            if reference:
                relative, _, pointer = reference.partition("#")
                document = json.loads(local_path(relative).read_text())
                for part in pointer.lstrip("/").split("/") if pointer else []:
                    document = document[part.replace("~1", "/").replace("~0", "~")]
    source_cache = {}
    title_pages = {r["item_id"]: r for r in data["title_pages"]}
    require(indexes["items"]["item_id"] == indexes["title_pages"]["item_id"], "Item/title-page keys differ")
    for row in data["items"]:
        require(not row["year_start"] or int(row["year_start"]) <= int(row["year_end"]), "Invalid year range: " + row["item_id"])
        require(row["year_start"] and 1482 <= int(row["year_start"]) <= int(row["year_end"]) <= 1705, "Item outside finalized date scope: " + row["item_id"])
        require(not row["suspected_reprint_of"] or row["suspected_reprint_of"] != row["item_id"], "Self-reprint relationship")
    merges = json.loads((ROOT / "scripts/inputs/item_merges.json").read_text())
    expected_populations = merges["expected_populations"]
    require(len(data["items"]) == expected_populations["items"], "Curated item population changed")
    aliases = {r["alias_id"]: r["item_id"] for r in merges["merges"]}
    require(len(aliases) == len(merges["merges"]), "Duplicate source identifiers in merge provenance")
    require(set(aliases.values()) <= indexes["items"]["item_id"], "Merge provenance points outside retained items")
    require(not set(aliases) & indexes["items"]["item_id"], "Merged alias still counted as an item")
    require(indexes["persons"]["person_id"] == indexes["item_persons"]["person_id"], "Unused person records remain")
    require(indexes["places"]["place_id"] == indexes["item_places"]["place_id"], "Unused place records remain")
    require(not ({"Firenze", "Louvain"} & indexes["places"]["preferred_name"]), "Unnormalized place identities remain")
    items = {r["item_id"]: r for r in data["items"]}
    for key,row in items.items():
        target=row['suspected_reprint_of']
        if target:
            require(int(row['year_start'])>=int(items[target]['year_start']), 'Suspected reprint points to a later date: '+key)
    relation_policy=json.loads((ROOT/'scripts/inputs/reprint_relationship_policy_2026-11-22.json').read_text())
    relation_audit=json.loads((ROOT/'scripts/inputs/reprint_relationship_resolution.json').read_text())
    expected_relations={x['item_id']:x['earlier_item_id'] for x in relation_audit['decisions'] if 'earlier_item_id' in x}
    require({k:r['suspected_reprint_of'] for k,r in items.items() if r['suspected_reprint_of']}==expected_relations, 'Exported suspected relationships differ from resolution audit')
    for decision in relation_audit['decisions']:
        if decision['outcome']=='same_year_metadata_convention':
            pair=decision['item_ids'];scores={k:sum(bool(items[k][f]) for f in relation_policy['same_year_completeness_fields']) for k in pair}
            require(scores==decision['completeness_scores'], 'Same-year metadata score changed')
            require(decision['earlier_item_id']==min(pair,key=lambda k:(-scores[k],k)), 'Same-year tie-break changed')
    curation = json.loads((ROOT / "scripts/inputs/curation.json").read_text())
    for key, decision in curation["date_decisions"].items():
        require(items[key]["year_start"] == items[key]["year_end"] == str(decision["year"]), "Curated date not applied: " + key)
    for key, decision in curation["item_decisions"].items():
        for field in ["ustc_id", "elements_books", "bibliographic_category"]:
            if field in decision:
                require(items[key][field] == decision[field], "Curated metadata not applied: " + key + "/" + field)
        if "languages" in decision:
            require(items[key]["languages"] == ", ".join(decision["languages"]), "Curated languages not applied: " + key)
        if "city" in decision.get("metadata", {}):
            actual_places = {r["place_as_recorded"] for r in data["item_places"] if r["item_id"] == key}
            require(actual_places == {decision["metadata"]["city"]}, "Corrected printing place not applied: " + key)
    ustc_review = json.loads((ROOT / "scripts/inputs/ustc_verification.json").read_text())
    for key, decision in ustc_review["items"].items():
        require(key in items, "USTC review refers to an absent item: " + key)
        sn = decision["ustc_id"]
        require(sn.isdigit() and items[key]["ustc_id"] == sn, "Verified USTC identifier not applied: " + key)
        record = ustc_review["records"][sn]
        require(record["year"] == items[key]["year_start"], "Verified USTC year differs: " + key)
        require(decision["source_url"] == record["url"] == "https://www.ustc.ac.uk/editions/" + sn, "USTC source URL differs: " + key)
    for key, citation in ustc_review["citations"].items():
        if citation["status"] == "verified":
            require(ustc_review["items"][citation["item_id"]]["ustc_id"] == citation["ustc_id"], "Citation/item USTC identifiers differ: " + key)
    for key, year in [("London_1680–81", "1680"), ("Mainz_1611_1612", "1611"), ("bib-248", "1491")]:
        require(items[key]["year_start"] == items[key]["year_end"] == year, "Author-selected date not applied: " + key)
        require("Source date" in items[key]["notes"], "Source-date note missing: " + key)
    require(items["Rome_1679"]["bibliographic_category"] == "Elements" and not items["Rome_1679"]["elements_books"], "Borelli author decision not applied")
    for key in ["RH6KEE"]:
        require(items[key]["bibliographic_category"] == "other mathematical book", "Stevin author decision not applied")
    require(items["Alcala_1637"]["languages"] == "Spanish", "Carducci author decision not applied")
    metadata_corrections = json.loads((ROOT / "scripts/inputs/metadata_corrections.json").read_text())["items"]
    catalogue = json.loads((ROOT / "scripts/inputs/catalogue_metadata_snapshot.json").read_text())["records"]
    catalogue_formats = {"2°": "Folio", "4°": "Quarto", "8°": "Octavo", "12°": "Duodecimo", "16°": "Sextodecimo", "18°": "Octodecimo"}
    for key, correction in metadata_corrections.items():
        if "short_title" in correction:
            require(items[key]["short_title"] == correction["short_title"], "Source-based short title not applied")
        if "format" in correction:
            require(items[key]["format"] == correction["format"], "Catalogue format not applied")
            if correction.get("format_source") == "live_assistant_catalogue":
                finding = json.loads((ROOT / "scripts/inputs/research_assistant_findings.json").read_text())["items"][key]["catalogue"]
                record = finding["edition"]
                require(record["sn"] == items[key]["ustc_id"] and record["year"] == items[key]["year_start"], "Assistant-selected catalogue identity differs")
                require(catalogue_formats[record["format"]] == correction["format"], "Assistant-selected catalogue format differs")
                continue
            records = catalogue[items[key]["ustc_id"]]
            formats = {r["format"] for r in records}
            require(len(formats) == 1 and catalogue_formats.get(next(iter(formats))) == correction["format"], "Ambiguous or unsupported catalogue format")
            require({r["year"] for r in records} == {items[key]["year_start"]}, "Catalogue-format year differs")
    for row in data["annotations"]:
        category = schemes[row["category_id"]]
        require(category["applies_to"] == "item", "Annotation uses segment-only category")
        values = json.loads(category["allowed_values"])
        require(not values or row["value"] in values, "Invalid annotation value: " + row["annotation_id"])
        reference = row["source_reference"]
        if "#" in reference:
            source, pointer = reference.split("#", 1)
            if source not in source_cache:
                source_cache[source] = json.loads(local_path(source).read_text())
            node = source_cache[source]
            for token in pointer.lstrip("/").split("/"):
                token = token.replace("~1", "/").replace("~0", "~")
                node = node[int(token)] if isinstance(node, list) else node[token]
    for row in data["segments"]:
        require(schemes[row["category_id"]]["applies_to"] == "segment", "Segment uses item-only category")
        require(row["start_offset"] != "" and row["end_offset"] != "", "Unaligned extraction exported as a segment")
        require(" | " not in row["text"], "Joined historical extraction exported as continuous text")
        if row["start_offset"]:
            tp = title_pages[row["item_id"]]
            require(bool(tp["transcription_path"]), "Offsets without distributed transcription")
            text = local_path(tp["transcription_path"]).read_text()
            require(text[int(row["start_offset"]):int(row["end_offset"])] == row["text"], "Incorrect evidence offsets: " + row["segment_id"])
    segments = {r["segment_id"]: r for r in data["segments"]}
    annotations = {r["annotation_id"]: r for r in data["annotations"]}
    recovered_dir = ROOT / "scripts/inputs/recovered"
    rules = json.loads((recovered_dir / "rules.json").read_text())["rules"]
    historical = json.loads((recovered_dir / "representative_features.json").read_text())
    snapshot = json.loads((ROOT / "scripts/inputs/research_inputs.json").read_text())
    # Independently verify every linked lexical trigger against the recovered
    # field restrictions and pattern; a same-item match alone is insufficient.
    from build_dataset import FEATURE_MAP
    inverse_features = {category: field for field, category in FEATURE_MAP.items()}
    for row in data["annotation_evidence"]:
        segment = segments[row["segment_id"]]
        annotation = annotations[row["annotation_id"]]
        key, cid = annotation["item_id"], annotation["category_id"]
        require(segment["item_id"] == key, "Evidence crosses items")
        if cid == EXPLANATORY_ROLE_CID:
            require(annotation["value"] in {"yes", "uncertain"}, "Invalid explanatory-role evidence value")
            require(segment["category_id"] == "reviewed_wording" and segment["source_reference"] == annotation["source_reference"], "Explanatory-role evidence reference differs")
            require(annotation["review_status"] == segment["review_status"] == "reviewed", "Explanatory-role evidence lacks agent review status")
            continue
        if cid == ANCIENT_AUTHORITY_CID:
            require(annotation["value"] in {"yes", "uncertain"}, "Invalid ancient-authority evidence value")
            require(segment["category_id"] == "reviewed_wording" and segment["source_reference"] == annotation["source_reference"], "Ancient-authority evidence reference differs")
            require(annotation["review_status"] == segment["review_status"] == "reviewed", "Ancient-authority evidence lacks agent review status")
            continue
        if cid.startswith(CREDENTIAL_TYPES_PREFIX):
            require(annotation["value"] in {"yes", "uncertain"}, "Invalid credential-type evidence value")
            require(segment["category_id"] == "reviewed_wording" and segment["source_reference"] == annotation["source_reference"], "Credential-type evidence reference differs")
            require(annotation["review_status"] == segment["review_status"] == "reviewed", "Credential-type evidence lacks agent review status")
            continue
        if cid.startswith("tp_") and cid not in {BOOK_COVERAGE_CID, CLAVIUS_CID}:
            require(annotation["value"] in {"yes", "primary_work", "named_component", "foundational_reference", "polemical_reference"}, "Reviewed evidence linked to a non-positive decision")
            require(segment["category_id"] == "reviewed_wording" and segment["source_reference"] == annotation["source_reference"], "Reviewed evidence differs from documented decision")
            require(annotation["review_status"] == segment["review_status"] == "reviewed", "Reviewed evidence lacks review status")
            continue
        if cid in {BOOK_COVERAGE_CID, CLAVIUS_CID}:
            require(annotation["value"] in {"yes", "uncertain"}, "Invalid book-coverage evidence value")
            require(segment["category_id"] == "reviewed_wording" and segment["source_reference"] == annotation["source_reference"], "Book-coverage evidence differs from reading")
            require(annotation["review_status"] == segment["review_status"] == "reviewed", "Book-coverage evidence lacks review status")
            continue
        if cid in {"has_clavius_reference", "has_commandino_reference"}:
            require(annotation["value"] == "yes", "Broad reference evidence on non-positive annotation")
            require(segment["source_reference"] == annotation["source_reference"], "Broad reference evidence source differs")
            continue
        if cid.startswith("euclid_use_"):
            require(annotation["value"] in {"yes", "no", "uncertain"}, "Invalid scoped evidence value")
            require(segment["category_id"] == "reviewed_wording" and segment["source_reference"] == annotation["source_reference"], "Euclid-use evidence differs from documented decision")
            require(annotation["review_status"] == segment["review_status"] == "reviewed", "Euclid-use evidence lacks agent review status")
            # Includes context explaining an uncertain reading or explicit negative relation.
            # Full scope, literal evidence and decision checks are in validate_euclid_use.
            continue
        require(annotation["value"] == "yes", "Positive trigger linked to non-positive annotation")
        candidates = [rules[cid]] if cid in rules else [rules[c] for c in ["inst_jesuit", "jesuit_religious"]] if cid == "jesuit_marked" else []
        field = inverse_features[segment["category_id"]]
        require(any(field in rule["fields"] and evaluate(rule, {field: segment["text"]}) for rule in candidates), "Evidence span does not trigger the documented predicate")
    checked = 0
    for row in data["annotations"]:
        if row["category_id"] in rules and row["item_id"] in historical:
            require(evaluate(rules[row["category_id"]], historical[row["item_id"]]) == (row["value"] == "yes"), "Recovered historical predicate changed")
            checked += 1
    full_checked = 0
    for key, fields in historical.items():
        for cid, rule in rules.items():
            if cid in snapshot["ecology"].get(key, {}):
                require(evaluate(rule, fields) == (snapshot["ecology"][key][cid] == "True"), "Historical source replay changed")
                full_checked += 1
    require(full_checked == 30856, "Historical source replay population changed")
    case_rows = list(csv.DictReader((recovered_dir / "euclid_reference_cases.csv").open()))
    require(len(case_rows) == 78 and all(eight_way(row) == row["euclid_outside_elements_route"] for row in case_rows), "Historical eight-way heuristic not reproduced")
    types = [r for r in data["annotations"] if r["category_id"] == "euclid_reference_type"]
    comparisons = json.loads((ROOT / "scripts/inputs/source_comparison.json").read_text())["items"]
    require(len(types) == sum(bool(title_pages.get(row["classification_key"], {}).get("transcription_path")) and not comparisons[row["classification_key"]].get("withhold_historical_classifications") for row in case_rows), "Recovered types exported outside eligible title-page evidence")
    items_by_key = {r["item_id"]: r for r in data["items"]}
    require(all(items_by_key[r["item_id"]]["bibliographic_category"] == "other mathematical book" for r in types), "Recovered outside-Elements types applied to Elements item")
    used_media = set()
    comparison = json.loads((ROOT / "scripts/inputs/source_comparison.json").read_text())
    curation = json.loads((ROOT / "scripts/inputs/curation.json").read_text())
    excluded = set(curation.get("excluded_items", {}))
    require(not excluded & set(items), "Author-excluded item still retained")
    require(set(comparison["items"]) == set(title_pages) | set(aliases) | excluded, "Incomplete source-comparison inventory including historical aliases and exclusions")
    upstream = json.loads((ROOT / "scripts/inputs/upstream_assistant_commit_675d6cd.json").read_text())
    require(hashlib.sha256((ROOT / "scripts/inputs/research_inputs.json").read_bytes()).hexdigest() == upstream["frozen_input_sha256"], "Frozen selected input changed during upstream import")
    from build_dataset import ident
    copies = {r["source_id"]: r for r in data["title_page_sources"]}
    for change in upstream["source_copy_changes"]:
        before, after = change["before"], change["after"]
        original = next(r for r in snapshot["source_copies"] if r == before) if before is not None else after
        sid = ident("source", original)
        if after is None:
            require(sid not in copies, "Withdrawn upstream source-copy association still exported")
            continue
        require(sid in copies, "Committed source-copy update missing")
        for exported, source in [("item_id", "key"), ("facsimile_url", "scan"), ("source_image_filename", "title_page_img"), ("image_rights_statement", "copyright")]:
            require(copies[sid][exported] == after[source], "Committed source-copy field differs: " + sid + "/" + exported)
    changed_texts = upstream["files"]["ocrflow/store/items_metadata/paratext_transcriptions.csv"]["changes"]
    for change in changed_texts:
        row = change["after"]
        text = "\n\n".join(row[f] for f in ["title", "imprint"] if row[f].strip()) + "\n"
        require(local_path(title_pages[row["key"]]["transcription_path"]).read_text() == text, "Committed assistant transcription differs")
        require(not title_pages[row["key"]]["image_path"], "Uncleared ProQuest image added to release media")
    semantic = json.loads((ROOT / "scripts/inputs/semantic_review.json").read_text())
    approved_categories = {c["category_id"]: c for c in json.loads((ROOT / "scripts/inputs/approved_classification_scheme.json").read_text())["categories"]}
    reviewed_annotations = [a for a in data["annotations"] if a["category_id"].startswith("tp_") and a["category_id"] not in {BOOK_COVERAGE_CID, CLAVIUS_CID, ANCIENT_AUTHORITY_CID, EXPLANATORY_ROLE_CID}]
    reviewed_by_item_category = {(a['item_id'],a['category_id']):a for a in reviewed_annotations}
    require(len(reviewed_by_item_category)==len(reviewed_annotations), 'Duplicate reviewed item/category assignment')
    require(len(reviewed_annotations) == sum(len(item["decisions"]) for item in semantic["items"].values()), "Unexpected source-reviewed assignments outside recorded reviews")
    for key, item in semantic["items"].items():
        require(comparison["items"][key]["status"] in {"matched", "corrected", "author_verified_text"}, "Reviewed semantics lack verified source")
        require(set(item["decisions"]) == set(approved_categories), "Incomplete approved-scheme review: " + key)
        require(hashlib.sha256(local_path(title_pages[key]["transcription_path"]).read_bytes()).hexdigest() == item["transcription_sha256"], "Reviewed semantics use stale text")
        reviewed_text = local_path(title_pages[key]["transcription_path"]).read_text()
        for cid, decision in item["decisions"].items():
            require(decision["value"] in approved_categories[cid]["allowed_values"], "Invalid reviewed semantic value: " + key + "/" + cid)
            require(bool(decision.get("rationale")), "Semantic review lacks rationale")
            evidence = decision.get("evidence", {})
            if decision["value"] not in {"no", "none", "unassessed"}:
                require(bool(evidence.get("wording")), "Positive or uncertain semantics lack supporting wording")
            if decision["value"] in {"no", "none"}:
                require(bool(evidence.get("locator")), "Negative semantics lack inspected scope")
            if "start_offset" in evidence:
                require(reviewed_text[evidence["start_offset"]:evidence["end_offset"]] == evidence["wording"], "Reviewed wording offsets changed: " + key + "/" + cid)
            match = reviewed_by_item_category.get((key,'tp_'+cid))
            require(match is not None and match['value'] == decision['value'], "Approved semantic decision not exported")
            if approved_categories[cid].get("provisional"):
                require(decision["value"] == "unassessed", "Provisional method category assessed contrary to author decision")
            if cid in {"philological_method", "symbolic_method"} and decision["value"] != "unassessed":
                method_review = item.get("method_review", {})
                require(method_review.get("scheme_version") == "approved-2", "Activated method lacks versioned item review: " + key)
                require(method_review.get("image_sha256") == item["witness"]["image_sha256"], "Method review witness differs: " + key)
    role_reviews = json.loads((ROOT / "scripts/inputs/item_reviews.json").read_text())["items"]
    for key, review in role_reviews.items():
        require(comparison["items"][key]["status"] in {"matched", "corrected"}, "Reviewed role lacks matching witness")
        for index, role in enumerate(review["roles"]):
            reference = "scripts/inputs/item_reviews.json#/items/" + key + "/roles/" + str(index)
            matches = [r for r in data["item_persons"] if r["source_reference"] == reference]
            require(len(matches) == 1 and matches[0]["role_as_recorded"] == role["role_as_recorded"], "Advertised role differs from review")
            require(segments[matches[0]["evidence_segment_id"]]["text"] == role["role_as_recorded"], "Advertised role evidence differs")
    for row in data["title_pages"]:
        review = comparison["items"][row["item_id"]]
        require(row["source_comparison_status"] == review["status"], "Source-comparison outcome differs from review record")
        if review.get("withhold_historical_classifications"):
            require(not any(a["item_id"] == row["item_id"] and a["method"] in {"retained_matrix", "derived_union", "recovered_heuristic"} for a in data["annotations"]), "Superseded title's historical classifications exported")
        if "witness" in review:
            witness = review["witness"]
            for field in ["source_url", "facsimile_url", "image_url", "leaf_reference", "image_sha256", "edition_identity", "rights_statement", "rights_metadata_url", "review_date"]:
                require(bool(witness.get(field)), "Incomplete remote-witness record: " + row["item_id"] + "/" + field)
            require(len(witness["image_sha256"]) == 64 and all(c in "0123456789abcdef" for c in witness["image_sha256"]), "Invalid remote image digest")
            require(row["image_examined"] == "yes", "Remote inspection not exported")
            require(witness["facsimile_url"] == row["facsimile_url"], "Exported facsimile differs from inspected witness")
            require(witness["redistributed"] is False, "Remote fetched image unexpectedly redistributed")
            if row["image_path"]:
                curated = json.loads((ROOT / "scripts/inputs/source_evidence.json").read_text())["items"][row["item_id"]]
                require(curated.get("image_path") == row["image_path"] and bool(curated.get("image_sha256")), "Bundled image lacks separate copy-specific curation")
                require(curated["image_sha256"] == hashlib.sha256(local_path(row["image_path"]).read_bytes()).hexdigest(), "Bundled curated image changed")
        if review["status"] in {"conflicting", "missing_transcription", "absent"}:
            require(not row["transcription_path"] and not row["image_path"], "Unresolved or absent title-page evidence exported")
        if "transcription" in review:
            require(local_path(row["transcription_path"]).read_text() == review["transcription"] + "\n", "Source-based transcription correction not applied")
        if row["title_page_status"] == "absent" or not row["transcription_path"]:
            require(not any(r["item_id"] == row["item_id"] for r in data["segments"]), "Segments exported without title-page text")
            require(not any(r["item_id"] == row["item_id"] and not r["category_id"].startswith("in_") and r["category_id"] not in {"elements_inclusion_basis", ADAPTER_GEOGRAPHY_CID, ADAPTER_PERSON_CID} and not (r["category_id"] in {BOOK_COVERAGE_CID, CLAVIUS_CID, ANCIENT_AUTHORITY_CID, EXPLANATORY_ROLE_CID, "has_clavius_reference", "has_commandino_reference"} and r["value"] == "unassessed") for r in data["annotations"]), "Title-page classification exported for unassessed item")
        for field in ["image_path", "transcription_path"]:
            if row[field]:
                require(local_path(row[field]).is_file(), "Missing media file: " + row[field])
                used_media.add(row[field])
        if row["image_path"]:
            require(row["image_redistribution_status"] == "permitted", "Uncleared image distributed: " + row["item_id"])
            copies = [r for r in data["title_page_sources"] if r["item_id"] == row["item_id"] and r["source_id"] in row["notes"]]
            require(len(copies) == 1 and copies[0]["image_redistribution_status"] == "permitted", "Image permission not tied to a specific source copy")
    present_media = {p.relative_to(ROOT).as_posix() for folder in ["sources/images", "sources/transcriptions"] for p in (ROOT / folder).glob("*") if p.is_file()}
    require(present_media == used_media, "Missing or unreferenced distributed media")
    for asset in package["x-assets"]:
        path = local_path(asset["path"])
        require(path.is_file(), "Missing asset: " + asset["path"])
        require(asset["hash"] == "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest(), "Asset hash mismatch: " + asset["path"])
    memberships = {(r["item_id"], r["category_id"]): r["value"] for r in data["annotations"]}
    for category, expected in expected_populations.items():
        if category == "items":
            continue
        actual = sum(memberships.get((key, category)) == "yes" for key in indexes["items"]["item_id"])
        require(actual == expected, category + ": population changed")
    freeze_path = ROOT / "scripts/inputs/release_population_freeze.json"
    if freeze_path.exists():
        frozen = json.loads(freeze_path.read_text())
        require(set(frozen["retained_item_ids"]) == set(items), "Frozen retained item membership changed")
        for category, frozen_ids in frozen["memberships"].items():
            actual_ids = {key for key in items if memberships.get((key, category)) == "yes"}
            require(actual_ids == set(frozen_ids), "Frozen analysis membership changed: " + category)
    for key, row in items.items():
        expected = memberships[(key, "in_comparison_1482_1705")] == "yes" and row["bibliographic_category"] == "Elements"
        require((memberships[(key, "in_elements_representatives_1482_1705")] == "yes") == expected, "Elements membership differs from item category")
        if curation["item_decisions"].get(key, {}).get("exclude_from_analyses"):
            require(all(memberships[(key, scope)] == "no" for scope in expected_populations if scope != "items"), "Analysis-excluded witness still counted: " + key)
    semantic = json.loads((ROOT / 'scripts/inputs/semantic_review.json').read_text())['items']
    approved = {c['category_id']:c for c in json.loads((ROOT / 'scripts/inputs/approved_classification_scheme.json').read_text())['categories']}
    source_evidence = json.loads((ROOT / 'scripts/inputs/source_evidence.json').read_text())['items']
    for key, review in semantic.items():
        require(key in items and comparison['items'][key]['status'] in {'matched','corrected','author_verified_text'}, 'Review lacks an eligible canonical source: ' + key)
        require(set(review['decisions']) == set(approved), 'Review lacks all23 decisions: ' + key)
        text = local_path(title_pages[key]['transcription_path']).read_text()
        require(hashlib.sha256(text.encode()).hexdigest() == review['transcription_sha256'], 'Reviewed text digest differs: ' + key)
        source = comparison['items'][key]
        digests = {source.get('image_sha256'),source.get('witness',{}).get('image_sha256'),source_evidence.get(key,{}).get('image_sha256')} - {None,''}
        if source['status'] == 'author_verified_text':
            verification = source['text_verification']
            require('origin_eip_csv' in snapshot['corpus_memberships'].get(key,[]), 'Author EiP text policy applied outside EiP membership: ' + key)
            require(verification['transcription_sha256'] == review['transcription_sha256'] and verification['complete_selected_title_text'], 'Author-verified text digest or scope differs: ' + key)
            require(review['witness'].get('image_sha256') is None and review['witness'].get('image_inspected') is False, 'Text-only review claims image verification: ' + key)
            require(title_pages[key]['image_examined']=='no' and not title_pages[key]['image_path'], 'Text-only verification exports an examined or redistributed image: ' + key)
        else:
            require(review['witness']['image_sha256'] in digests, 'Review image differs from accepted own witnesses: ' + key)
        for cid, decision in review['decisions'].items():
            value = decision['value']; evidence = decision.get('evidence',{})
            require(value in approved[cid]['allowed_values'] and decision.get('rationale'), 'Invalid or unexplained semantic decision: ' + key + '/' + cid)
            require(memberships.get((key,'tp_'+cid)) == value, 'Export differs from semantic reading: ' + key + '/' + cid)
            require(evidence.get('locator') if value in {'no','none'} else evidence.get('wording') or value=='unassessed', 'Semantic evidence missing: ' + key + '/' + cid)
            if 'start_offset' in evidence:
                require(text[evidence['start_offset']:evidence['end_offset']] == evidence['wording'], 'Semantic evidence span differs: ' + key + '/' + cid)
    if (ROOT / 'scripts/inputs/release_freeze.json').exists():
        release = json.loads((ROOT / 'scripts/inputs/release_freeze.json').read_text())
        require(package['version'].removeprefix('v')==release['version'].removeprefix('v'), 'Package version differs from frozen release')
        for name, expected_digest in release['input_sha256'].items():
            require(hashlib.sha256((ROOT/'scripts/inputs'/name).read_bytes()).hexdigest()==expected_digest, 'Frozen release input changed: ' + name)
        eligible = {k for k,p in title_pages.items() if p['source_comparison_status'] in {'matched','corrected','author_verified_text'}}
        require(set(semantic)==eligible, 'Frozen release has pending eligible leaf reviews')
        require(all(d['value']!='unassessed' for r in semantic.values() for d in r['decisions'].values()), 'Frozen release has incomplete category readings')
    validate_euclid_use(ROOT, data)
    validate_credential_types(ROOT, data)
    validate_credential_tables(ROOT, data)
    validate_ancient_authority(ROOT, data)
    validate_explanatory_role(ROOT, data)
    validate_book_coverage(ROOT, data)
    validate_clavius_following(ROOT, data)
    validate_clavius_reference(ROOT, data)
    validate_commandino_reference(ROOT, data)
    validate_adapter_geography(ROOT, data)
    validate_adapter_person_geography(ROOT, data)
    # Check author-promoted visual readings against their exact population and provenance.
    illustration = json.loads((ROOT / "scripts/inputs/illustration_review_2026-11-23.json").read_text())
    held_visual = set(json.loads((ROOT / "scripts/inputs/temporary_corpus_hold_2026-11-23.json").read_text())["item_ids"])
    expected_visual = {key for key, row in items.items() if row["bibliographic_category"] == "Elements" and key not in held_visual}
    require(set(illustration["items"]) == expected_visual, "Illustration audit differs from its preserved 23 November Elements population")
    for key, visual in illustration["items"].items():
        require(title_pages[key]["has_illustration"] == visual["has_illustration"], "Illustration reading not exported: " + key)
        require(bool(visual["rationale"]), "Illustration rationale missing: " + key)
        if visual["has_illustration"] == "image unavailable":
            require(not visual["image_filename"] and visual["image_sha256"] is None, "Unavailable illustration image has a witness: " + key)
        else:
            digest = visual["image_sha256"] or ""
            require(bool(visual["image_filename"]) and bool(visual["image_url"]) and len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), "Illustration witness missing: " + key)
    for value, expected in illustration["expected_counts"].items():
        require(sum(row["has_illustration"] == value for row in illustration["items"].values()) == expected, "Illustration count differs: " + value)
    require(all(title_pages[key]["has_illustration"] == "" for key in illustration["previous_unassessed_item_ids"]), "Unassessed illustration values must be blank")
    require("1QQS64" not in items, "Explicitly deleted Stevin record restored")
    holds = json.loads((ROOT / "scripts/inputs/temporary_corpus_hold_2026-11-23.json").read_text())
    held_ids = set(holds["item_ids"])
    require(len(held_ids) == 30 and held_ids <= set(items), "Temporary-hold inventory changed")
    require(all((memberships[(key, "in_comparison_1482_1705")] == "yes") == (key not in held_ids | excluded_ids(ROOT)) for key in items), "Active item or temporary-hold count differs from author decision")
    require(len(excluded_ids(ROOT)) == 13 and not held_ids & excluded_ids(ROOT), 'Full-transcription exclusion inventory changed')
    require({key for key in items if memberships[(key, 'in_comparison_1482_1705')] == 'yes'} == set(semantic), 'Active corpus must exactly match accepted full-transcription reviews')
    require(not excluded_ids(ROOT) & set(semantic), 'Excluded item has an accepted semantic review')
    require(not held_ids & set(semantic), "Verified semantic review unexpectedly belongs to temporarily held item")
    policy = json.loads((ROOT / "scripts/inputs/item_counting_policy_2026-11-23.json").read_text())
    require(set(policy["promoted_reprint_item_ids"]) <= set(items), "A retained reprint was removed")
    require("ustc-38" in items and "ustc-9" in items, "Unresolved publisher-disagreement records merged")
    require(not any("bibliography_keys" in TABLES[t] or "translation_en" in TABLES[t] for t in TABLES), "Excluded columns reintroduced")
    require(package["licenses"][0]["name"] == "CC-BY-4.0" and package["x-code-license"]["name"] == "MIT", "Licence split differs from author instruction")
    print("Validated " + str(len(TABLES)) + " CSV schemas, keys, aliases, category values, offsets, media rights, checksums, curated populations, 30,856 historical predicates, 78 recovered types and all lexical evidence links.")


if __name__ == "__main__":
    main()
