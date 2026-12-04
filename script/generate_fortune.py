#!/usr/bin/env python3
"""generate_fortune.py — a fortune from Sister Ponderosa.

Sister Ponderosa, Ph.D., Oracle of the Inner Pond, is a fictional
goose fortune teller in an INTROSPECTIVE mood. Each run picks a
random fortune, renders it inside an ASCII border (the fortune on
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
import textwrap
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Persona (introspective mood)
# ---------------------------------------------------------------------------

ORACLE_NAME = "Sister Ponderosa, Ph.D."
ORACLE_TITLE = "Oracle of the Inner Pond"
MOOD = "introspective"

FORTUNES: list[str] = [
    (
        "The answer you keep looking for is not out there; it is in "
        "here, and it has been waving for a while. You are not lost. "
        "You are merely thinking very slowly, and very seriously."
    ),
    (
        "You have been carrying other people's opinions like stones "
        "in your pockets. Tilt your head and let them pour out. The "
        "pond does not judge; it only reflects, and right now it is "
        "showing you lighter."
    ),
    (
        "Introspection is a mirror, not a maze. There is no exit to "
        "find and no self to solve. Stand still in front of it long "
        "enough, and the reflection waves back."
    ),
    (
        "The loudest thought in your head is rarely the truest one. "
        "Give the quiet thought a seat at the table. It has been "
        "holding its tongue out of politeness."
    ),
    (
        "You are not a riddle to be solved; you are a pond to be "
        "understood, with moods, depths, and the occasional sassy "
        "goose. Sit by your own shore today."
    ),
    (
        "What you resist, persists. What you reflect upon, dissolves "
        "— at least the sharp edges do. Go on, stare into your own "
        "depths. I will honk if you start looking too pretty."
    ),
    (
        "The past is a ripple that has already passed. The future is "
        "one that has not yet come. You exist in this one, still "
        "moment, and for once, that is enough."
    ),
    (
        "You keep asking the pond for directions, but the pond has "
        "no directions; it only has depth. And so do you. Go a "
        "little deeper — but not so deep that you miss dinner."
    ),
]

# The sassy goose, mid-ponderation. One eyebrow raised in quiet
# judgment, beak of opinion, folded wing, webbed feet, standing on
# a little water, and a speech bubble for the uninitiated.
GOOSE = r"""
      .----------------.
      | hmph. you've   |
      | mused on this  |
      | before. I've   |
      | seen the look. |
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

GOOSE_CAPTION = "* hmph. deep thoughts, delivered with attitude. *"

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

INNER_WIDTH = 56  # columns between the side borders
WRAP_WIDTH = 46   # wrap width for the fortune text
QUOTE_INDENT = 4  # left indent for the fortune text

TITLE_FLOURISH = "*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~"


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


def build_fortune(fortune: str, when: str) -> str:
    """Render the full bordered fortune for one fortune text."""
    wrapped = textwrap.wrap(fortune, WRAP_WIDTH) or ["..."]

    quote = []
    for i, line in enumerate(wrapped):
        if i == 0:
            quote.append(f'"{line}')
        elif i == len(wrapped) - 1:
            quote.append(f"{line}\"")
        else:
            quote.append(line)

    content: list[str] = [
        "",
        _center(TITLE_FLOURISH),
        _center("T H E   P E N S I V E   G O O S E"),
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
            _center(f"cast upon {when} by the oracle of the pond"),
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
        "# \U0001fABF Fortune of the Introspective Goose\n\n"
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
