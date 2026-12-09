#!/usr/bin/env python3
"""Madam Moiselle perfume, inspired-by DIY recipe.

Writes one short recipe to /output/entry.txt. Pure standard library.
The recipe is built from the public scent notes, grouped top / heart /
base, with drop counts and a carrier oil, plus maceration and safety.
A fidelity guard checks every public note is named before writing.
"""

import os
import stat

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 280

# (note name, drops) per accord, in the order they unfold on skin.
TOP = [("orange", 3), ("mandarin", 2), ("bergamot", 2), ("orange blossom", 1)]
HEART = [("Turkish rose", 2), ("jasmine", 2), ("ylang ylang", 1), ("mimosa", 1)]
BASE = [
    ("patchouli", 2),
    ("white musk", 1),
    ("vanilla", 1),
    ("vetiver", 1),
    ("tonka", 1),
    ("opoponax", 1),
]
CARRIER = "8 ml jojoba"
MACERATION = "Rest 2 weeks, shake daily."
SAFETY = "Patch-test; never undiluted."

ALL_NOTES = [name for group in (TOP, HEART, BASE) for name, _ in group]


def accord(label, notes):
    """Render one accord as 'label N note, N note, ...'."""
    parts = ["%d %s" % (drops, name) for name, drops in notes]
    return "%s %s" % (label, ", ".join(parts))


def build_recipe():
    """Assemble the full recipe text from the note groups."""
    accords = "; ".join(
        [accord("top", TOP), accord("heart", HEART), accord("base", BASE)]
    )
    return "Madam Moiselle DIY: %s in %s. %s %s" % (
        accords,
        CARRIER,
        MACERATION,
        SAFETY,
    )


def check_fidelity(text):
    """Every public note must be named, or the recipe is unfaithful."""
    missing = [note for note in ALL_NOTES if note.lower() not in text.lower()]
    if missing:
        raise ValueError("recipe omits notes: %s" % ", ".join(missing))
    return len(ALL_NOTES)


def validate(text):
    """Gate: 1-280 chars, UTF-8, not only whitespace."""
    if not text.strip():
        raise ValueError("entry is empty or whitespace only")
    if len(text) > MAX_CHARS:
        raise ValueError("entry is %d chars, over the 280 limit" % len(text))
    text.encode("utf-8")
    return len(text)


def write_output(text):
    """Write the recipe, force world-readable mode, read it back."""
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    os.chmod(OUTPUT_PATH, 0o644)
    with open(OUTPUT_PATH, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != text:
        raise ValueError("read-back mismatch")
    mode = stat.S_IMODE(os.stat(OUTPUT_PATH).st_mode)
    if mode != 0o644:
        raise ValueError("output mode is %o, expected 644" % mode)
    return written, mode


def main():
    recipe = build_recipe()
    note_count = check_fidelity(recipe)
    size = validate(recipe)
    written, mode = write_output(recipe)
    print(
        "wrote %s (%d chars, %d notes, mode %o)"
        % (OUTPUT_PATH, size, note_count, mode)
    )


if __name__ == "__main__":
    main()
