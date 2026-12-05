#!/usr/bin/env python3
"""generate_fortune.py — a fortune from Madame Plume.

Madame Plume, Poet Laureate of the Rhyming Reeds, is a fictional
goose fortune teller in a POETIC mood. Each run picks a random
rhyming verse, renders it inside an ASCII border (the fortune on
top, a divider, then a sassy goose underneath), and writes the
result to ``fortune.md`` in the current directory.

If ``fortune.md`` already exists, it is moved into the ``old/``
folder (stamped with the current date and time) and a fresh
fortune is written in its place.

Usage:
    python3 generate_fortune.py [seed]
"""

from __future__ import annotations

import random
import shutil
import sys
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Persona (poetic mood)
# ---------------------------------------------------------------------------

ORACLE_NAME = "Madame Plume, Poet Laureate"
ORACLE_TITLE = "of the Rhyming Reeds"
MOOD = "poetic"

# Rhyming verses, one per line. Slightly sassy, mostly sincere.
FORTUNES: list[list[str]] = [
    [
        "The stars have stitched a new design",
        "around the lettering of your name.",
        "What you call a mere coincidence —",
        "they call a promise, not a game.",
    ],
    [
        "Gold will come — you've been told;",
        "it grows the more you give.",
        "A fortune is not what you hold —",
        "it's the light you let it live.",
    ],
    [
        "A quarrel turns to gentle laughter",
        "before the next full moon;",
        "a book once closed swings wide open —",
        "walk through it, don't look down.",
    ],
    [
        "Hold your dreams a little lighter still —",
        "heavy dreams crack the crystal.",
        "Walk softly where the willows sway;",
        "the river does the carrying.",
    ],
    [
        "Someone you dismissed holds the key,",
        "patient as a reed.",
        "The door was never really locked —",
        "you were only on the wrong side of it.",
    ],
    [
        "Be kind — it suits you.",
        "Wear it like a hat.",
        "The world is full of storms —",
        "be someone's weather.",
    ],
    [
        "You are not behind — you are in the second act;",
        "the first was just you learning the lines.",
        "What you call a stumble,",
        "the reeds call a figure in the dance.",
    ],
]

# The sassy goose, mid-quip. One raised brow, a beak of opinion,
# folded wings, webbed feet, standing on a little water, with a
# speech bubble for the uninitiated.
GOOSE = r"""
      .----------------.
      | hmph. poetry   |
      | is honking in  |
      | three-four     |
      | time.          |
      '--------,-------'
                 \
                   \
                     .-^-.
                    /  o  \
                    \   > /
                     '---'
                         |
                         |
                         |
                         |
                   ______|
                  /      \
                 /  ____  \
                |  |    |  \
                |  |    |  |
                 \  \__/  /
                  \_______/
                    |  |
                    |  |
                   _|  |_
                  (______)
                 ~ ~ ~ ~ ~
""".strip("\n")

GOOSE_CAPTION = "* hmph. verse first, sass second. *"

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

INNER_WIDTH = 56  # columns between the side borders
QUOTE_INDENT = 4  # left indent for the fortune text

TITLE_FLOURISH = "*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~"


def _center(text: str) -> str:
    """Center a line within the inner width (truncating if too long)."""
    return text.center(INNER_WIDTH)[:INNER_WIDTH]


def _divider() -> str:
    """A pond-styled divider line spanning the full inner width."""
    left = INNER_WIDTH // 2 - 1
    right = INNER_WIDTH - left - 1
    return "~" * left + "*" + "~" * right


def _box(content: list[str]) -> str:
    """Wrap content lines in an ASCII border."""
    top = "+" + "=" * INNER_WIDTH + "+"
    bottom = "+" + "-" * INNER_WIDTH + "-"
    rows = [top]
    for line in content:
        if len(line) > INNER_WIDTH:
            raise ValueError(f"line wider than the border: {line!r}")
        rows.append("|" + line.ljust(INNER_WIDTH) + "|")
    rows.append(bottom)
    return "\n".join(rows)


def build_fortune(poem: list[str], when: str) -> str:
    """Render the full bordered fortune for one verse."""
    quote: list[str] = []
    for i, line in enumerate(poem):
        if i == 0:
            quote.append(f'"{line}')
        elif i == len(poem) - 1:
            quote.append(f'{line}"')
        else:
            quote.append(line)

    content: list[str] = [
        "",
        _center(TITLE_FLOURISH),
        _center("T H E   P O E T I C   G O O S E"),
        _center(TITLE_FLOURISH),
        "",
        _center("~ a fortune from ~"),
        _center(ORACLE_NAME),
        _center(ORACLE_TITLE),
        _center(f"mood: {MOOD}"),
        "",
    ]
    content.extend(" " * QUOTE_INDENT + line for line in quote)
    content.extend(
        [
            "",
            " " * (QUOTE_INDENT + 2) + f"— {ORACLE_NAME}",
            "",
        ]
    )

    # Divider between the fortune (above) and the sassy goose (below).
    content.append(_center(_divider()))
    content.append("")

    # The sassy goose, below the divider.
    content.extend(_center(line) for line in GOOSE.splitlines())
    content.extend(
        [
            "",
            _center(GOOSE_CAPTION),
            "",
            _center(f"cast upon {when} by the poet of the reeds"),
            "",
        ]
    )
    return _box(content)


def main() -> None:
    if len(sys.argv) > 1:
        random.seed(int(sys.argv[1]))

    now = datetime.now()
    when = now.strftime("%Y-%m-%d %H:%M")
    poem = random.choice(FORTUNES)
    box = build_fortune(poem, when)

    document = (
        "# \U0001fABF Fortune of the Poetic Goose\n\n"
        f"*{ORACLE_NAME} — {ORACLE_TITLE}, "
        f"mood: {MOOD} — cast on {when}*\n\n"
        f"```text\n{box}\n```\n"
    )

    out = Path("fortune.md")
    if out.exists():
        old_dir = Path("old")
        old_dir.mkdir(exist_ok=True)
        stamp = now.strftime("%Y%m%d_%H%M%S")
        dest = old_dir / f"fortune_{stamp}.md"
        n = 1
        while dest.exists():
            n += 1
            dest = old_dir / f"fortune_{stamp}_{n}.md"
        shutil.move(str(out), str(dest))
        print(f"existing {out} moved to {dest}")

    out.write_text(document, encoding="utf-8")
    print(f"fortune written to {out}\n")
    print(box)


if __name__ == "__main__":
    main()
