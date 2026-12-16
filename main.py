#!/usr/bin/env python3
"""Write the Kitchen Candle recipe card to $MAKEFUN_OUTPUT_DIR/entry.txt.

Stdlib-only and deterministic. The bounty gate requires /output/entry.txt
to be UTF-8 text of 1 to 1000 characters. The card is an original
inspired-by blend built only from the public Mahogany Teakwood notes
(rich mahogany, black teakwood, dark oak, frosted lavender), with
weighable amounts that add up: 180 g soy container wax plus 18 g
fragrance oils (10% of wax weight), split 7 + 6 + 3 + 2 = 18 g, poured
into a 240 ml jar with a 76 mm inside diameter and an ECO-10 cotton
wick. Self-checks on every run: character gate, all four notes present,
fragrance math, and a byte-identical round-trip read-back. Exits
non-zero if any check fails.
"""

import os
import sys

ENTRY = """Kitchen Candle — Inspired by Mahogany Teakwood (original blend from the public notes, not the proprietary formula)
Makes one 240 ml jar, 76 mm inside diameter.
You need: 180 g soy container wax; 18 g candle-safe fragrance oils total (10% of wax weight): 7 g rich mahogany, 6 g black teakwood, 3 g dark oak, 2 g frosted lavender; one ECO-10 cotton wick with sticker.
1. Stick the wick center in the dry jar; warm the jar to reduce wet spots.
2. Melt wax in a double boiler to 82°C, stirring, checked on a thermometer; take off the heat.
3. Cool to 71°C, add all 18 g fragrance, stir slowly for 2 minutes.
4. At 60°C pour slowly down the jar side, stopping 12 mm below the rim; re-center the wick with a clothespin across the top.
5. Cool undisturbed 24 hours at room temperature, then lid on and cure 14 days before the first burn; soy needs it for throw.
Trim wick to 6 mm before lighting. Burn max 4 hours at a time on a heatproof surface, never unattended."""

WAX_G = 180
FRAGRANCE_G = 18
NOTE_GRAMS = {"mahogany": 7, "teakwood": 6, "oak": 3, "lavender": 2}

OUTPUT_NAME = "entry.txt"


def validate(text: str) -> str | None:
    """Return an error message if the recipe card breaks a gate, else None."""
    if not 1 <= len(text) <= 1000:
        return f"entry is {len(text)} characters, must be 1-1000"
    if not text.strip():
        return "entry is only whitespace"
    for note in ("rich mahogany", "black teakwood", "dark oak", "frosted lavender"):
        if note not in text.lower():
            return f"public note missing: {note}"
    if sum(NOTE_GRAMS.values()) != FRAGRANCE_G:
        return "note grams do not add up to total fragrance"
    if FRAGRANCE_G * 10 != WAX_G:
        return "fragrance load is not 10% of wax weight"
    return None


def verify_roundtrip(path: str, data: bytes) -> str | None:
    """Read the file back; return an error message if it differs, else None."""
    with open(path, "rb") as f:
        back = f.read()
    if back != data:
        return "round-trip bytes differ"
    if back.decode("utf-8") != ENTRY:
        return "decoded text differs"
    return None


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, OUTPUT_NAME)

    error = validate(ENTRY)
    if error is not None:
        print(f"error: {error}", file=sys.stderr)
        return 1

    data = ENTRY.encode("utf-8")

    with open(path, "wb") as f:
        f.write(data)

    error = verify_roundtrip(path, data)
    if error is not None:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(f"wrote {path} ({len(ENTRY)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
