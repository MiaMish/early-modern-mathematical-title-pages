"""Conservative literal alignment; never use fuzzy word similarity as evidence."""
import re
import unicodedata


def normalized(text):
    """Return normalized characters and their original code-point positions.

    Ignore line-wrap hyphenation, normalize compatibility ligatures/long s and
    case, and collapse whitespace. Preserve punctuation and all other letters.
    This locates text; it does not validate an extraction's semantic category.
    """
    omitted = set()
    for match in re.finditer(r"(?<=\w)[-‐]\s*\n\s*(?=\w)", text):
        omitted.update(range(match.start(), match.end()))
    chars, positions = [], []
    for offset, char in enumerate(text):
        if offset in omitted:
            continue
        for value in unicodedata.normalize("NFKC", char).casefold():
            if value.isspace():
                value = " "
                if not chars or chars[-1] == " ":
                    continue
            chars.append(value)
            positions.append(offset)
    if chars and chars[-1] == " ":
        chars.pop()
        positions.pop()
    return "".join(chars), positions


def locate(text, phrase):
    """Return a unique original-text span, or an explicit failure reason."""
    haystack, positions = normalized(text)
    needle, _ = normalized(phrase)
    if not needle:
        return None, "empty"
    starts = [m.start() for m in re.finditer("(?=" + re.escape(needle) + ")", haystack)]
    if len(starts) != 1:
        return None, "ambiguous" if starts else "unmatched"
    start = starts[0]
    return (positions[start], positions[start + len(needle) - 1] + 1), "aligned"
