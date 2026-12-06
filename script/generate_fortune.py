#!/usr/bin/env python3
"""generate_fortune.py — a fortune from Grandma Feather.

Grandma Feather, Keeper of the Deep Waters, is a fictional goose
fortune teller in a WISE mood. Each run picks a random aphorism of
hard-won wisdom, renders it inside an ASCII border (the fortune on
top, a divider, then a sassy goose underneath), and writes the result
to ``fortune.md`` in the current directory.

If ``fortune.md`` already exists, it is moved into the ``old/``
folder (stamped with the current date and time) and a fresh fortune
is written in its place.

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
# Persona (wise mood)
# ---------------------------------------------------------------------------

ORACLE_NAME = "Grandma Feather"
ORACLE_TITLE = "Keeper of the Deep Waters"
MOOD = "wise"

# Wise aphorisms, three lines each. Earned, not ornamental; a pinch
# of sass because even wisdom honks.
FORTUNES: list[list[str]] = [
    [
        "You keep asking the lake when the fish will bite.",
        "The lake answers: feed the water; the fish come.",
        "Tend what is near; the far will arrive on its own.",
    ],
    [
        "You are not behind; you are in the middle.",
        "Everything you called a setback",
        "was the reed learning to bend without breaking.",
    ],
    [
        "The loudest honk on the pond",
        "belongs to the bird least certain of itself.",
        "Your quiet, in that company, is worth a fortune.",
    ],
    [
        "You fear you have forgotten your way.",
        "No — you have simply not looked up yet.",
        "Your head is up; your way is where it points.",
    ],
    [
        "Do not carry the stone to the water.",
        "Stand still long enough,",
        "and the water will rise to meet it.",
    ],
    [
        "The answer outgrows the question you are asking.",
        "Make the question small.",
        "Make the question true.",
    ],
    [
        "You were given a long shadow on purpose.",
        "It stretches ahead of you",
        "so you can see how far you have come first.",
    ],
    [
        "Patience is not waiting.",
        "It is paying attention while you wait.",
        "The difference is everything.",
    ],
]

# The sassy goose: tiny top hat, monocle, folded wings, webbed feet,
# standing on a little water, with a speech bubble for the uninitiated.
GOOSE = r"""
      .----------------.
      | hmph. wisdom   |
      | is free. sass  |
      | is at a cost.  |
      '--------,-------'
                 \
                   \
                   ______
                  |     |
                  |_____|
                    .-^-.
                   / (O) \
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

GOOSE_CAPTION = "* hmph. I have seen this future before. It suits you. *"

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


def build_fortune(lines: list[str], when: str) -> str:
    """Render the full bordered fortune for one aphorism."""
    quote: list[str] = []
    for i, line in enumerate(lines):
        if i == 0:
            quote.append(f'"{line}')
        elif i == len(lines) - 1:
            quote.append(f'{line}"')
        else:
            quote.append(line)

    content: list[str] = [
        "",
        _center(TITLE_FLOURISH),
        _center("T H E   W I S E   G O O S E"),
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
            _center(f"cast upon {when} by the deep waters"),
            "",
        ]
    )
    return _box(content)


def main() -> None:
    if len(sys.argv) > 1:
        random.seed(int(sys.argv[1]))

    now = datetime.now()
    when = now.strftime("%Y-%m-%d %H:%M")
    fortune = random.choice(FORTUNES)
    box = build_fortune(fortune, when)

    document = (
        "# \U0001FABF Fortune of the Wise Goose\n\n"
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
