"""Replay recovered lexical predicates; this module does not perform semantic review."""
import re
import unicodedata


def normalize(text, mode):
    if mode == "lower_whitespace":
        return re.sub(r"\s+", " ", text.lower()).strip()
    if mode == "ascii_words":
        text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
        return re.sub(r"[^a-z0-9]+", " ", text)
    raise ValueError(mode)


def evaluate(rule, fields):
    text = " | ".join(fields.get(field, "") for field in rule["fields"] if fields.get(field, "").strip())
    text = normalize(text, rule["normalization"])
    if rule.get("nonempty"):
        return bool(text.strip())
    return any(re.search(pattern, text, re.I) for pattern in rule["patterns"])


def evidence_fields(rule, fields):
    """Return fields independently triggering the recovered predicate.

    A match spanning joined fields is not assigned to a single segment. No links
    are invented for absent, conflicting or group-only evidence.
    """
    if not evaluate(rule, fields):
        return []
    result = []
    for field in rule["fields"]:
        text = normalize(fields.get(field, ""), rule["normalization"])
        hit = bool(text.strip()) if rule.get("nonempty") else any(re.search(pattern, text, re.I) for pattern in rule["patterns"])
        if hit:
            result.append(field)
    return result


def eight_way(row):
    """Faithful replay of the old heuristic's ordered, last-match-wins rules.

    The original searched all case-table columns, including subject metadata,
    rather than title-page text alone. The output category is excluded as input.
    """
    text = " | ".join(value for key, value in row.items() if key != "euclid_outside_elements_route").lower()
    route = "other Euclid/Elements reference"
    steps = [
        (["practical geometry", "geometria practica", "pratique", "prattica", "feldm", "landtm", "survey", "surveyor", "agrimens", "measuring", "mensuration", "abmassen", "visieren", "instrument"], "Euclidean practical geometry / measurement"),
        (["architecture", "perspective", "perspectiva", "regular bodies", "corporum regularium", "plato", "painter", "maler", "architect"], "visual/spatial arts using Euclidean geometry"),
        (["arithmetic", "arithmetica", "rami", "diophant", "algebra", "trigonometry", "sinuum", "logarithm"], "mixed mathematical system with Euclidean geometry"),
        (["new geometry", "nuova geometria", "nova geometr", "euclide rinnovato", "nouveaux elemens", "novo ordine", "new order", "elementa geometrica novo ordine", "speciosae elementa"], "new/reformed Elements-like geometry"),
        (["quinto libro", "dixiesme liure", "tenth book", "first book of euclid", "premier livre d'euclide", "second book", "doctrine of proportion", "books of euclid"], "selected Euclidean book/proposition extract"),
    ]
    for patterns, label in steps:
        if any(pattern in text for pattern in patterns):
            route = label
    if any(pattern in text for pattern in ["phaenomena", "catoptrica", "optica", "data", "levi", "ponderoso"]) and "element" in text:
        route = "Euclidean corpus beyond the Elements"
    if any(pattern in text for pattern in ["euclides applicatus", "evclides applicatvs"]):
        route = "applied Euclid as encyclopedic program"
    return route
