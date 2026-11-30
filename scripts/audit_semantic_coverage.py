#!/usr/bin/env python3
"""Inventory source eligibility and explicit review coverage without inferring decisions."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    with (ROOT / "data/title_pages.csv").open(newline="") as handle:
        pages = {row["item_id"]: row for row in csv.DictReader(handle)}
    reviews = json.loads((ROOT / "scripts/inputs/semantic_review.json").read_text())["items"]
    eligible = {key for key, row in pages.items() if row["source_comparison_status"] in {"matched", "corrected", "author_verified_text"}}
    assert set(reviews) <= eligible
    scheme = json.loads((ROOT / "scripts/inputs/approved_classification_scheme.json").read_text())
    active = {c["category_id"] for c in scheme["categories"] if not c.get("provisional")}
    partial = sorted(key for key, review in reviews.items() if any(review["decisions"][cid]["value"] == "unassessed" for cid in active))
    pending = sorted(eligible - reviews.keys())
    outside = sorted(set(pages) - eligible)
    audit = {
        "scope": "Current retained items, after documented aliases; no representative inheritance.",
        "status": "incomplete" if pending or partial else "eligible_scope_reviewed",
        "retained_items": len(pages),
        "matching_leaf_items": len(eligible),
        "image_inspected_matching_leaf_items": sum(p['source_comparison_status'] in {'matched','corrected'} for p in pages.values()),
        "author_verified_text_items": sum(p['source_comparison_status']=='author_verified_text' for p in pages.values()),
        "reviewed_items": len(reviews),
        "all_active_categories_reviewed_items": len(reviews) - len(partial),
        "partially_reviewed_items": len(partial),
        "pending_matching_leaf_items": len(pending),
        "pending_active_category_review_items": len(pending) + len(partial),
        "outside_matching_leaf_scope": dict(sorted(Counter(pages[k]["source_comparison_status"] for k in outside).items())),
        "reviewed_item_ids": sorted(reviews),
        "pending_item_ids": pending,
        "partially_reviewed_item_ids": partial,
        "outside_scope_item_ids": outside,
        "limitations": [
            "Coverage inventory only: no new semantic decisions or evidence inspection is performed by this script.",
            "Pending or ineligible items are unassessed, not negative. Partial readings do not estimate corpus prevalence.",
            "Philological and symbolic methods are active under approved-2; prior reviews without method assessment remain partial, with unassessed values rather than automatic negatives.",
            "Human assistant assignment completed in research_assistant_completion_2026-11-22.json; unavailable witnesses are recorded outcomes. The author corrected ustc-59 to USTC 6017044 and confirmed it as a duplicate of ustc-33; it is now merged and no source-identity conflict remains. The possible second-volume/reprint history of ustc-26 remains an explicit follow-up; ustc-34 is now merged into ustc-15 by author confirmation.",
        ],
    }
    destination = ROOT / "validation/semantic_coverage.json"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: value for key, value in audit.items() if key.endswith("items") or key == "status"}, sort_keys=True))


if __name__ == "__main__":
    main()
