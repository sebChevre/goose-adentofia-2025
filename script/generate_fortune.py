#!/usr/bin/env python3
"""generate_fortune.py — a fortune from Pensina.

Pensina the Seventh, Keeper of the Still Crystal Pond, is a fictional
goose fortune teller in a deeply INTROSPECTIVE mood. Each run picks a
random reflective (but sassy) pronouncement, renders it inside an ASCII
border (the fortune on top, a divider, then the sassy goose underneath),
and writes the result to ``fortune.md`` in the current directory.

If ``fortune.md`` already exists, it is moved into the ``old/`` folder
(stamped with the current date and time) and a fresh fortune is written
in its place.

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
# Persona (introspective mood)
# ---------------------------------------------------------------------------

ORACLE_NAME = "Pensina the Seventh"
ORACLE_TITLE = "Keeper of the Still Crystal Pond"
MOOD = "introspective"

# Introspective, sassy pronouncements. Three lines each; delivered like a
# pond stilling, not a sermon.
FORTUNES: list[list[str]] = [
    [
        "You have been carrying other people's opinions",
        "like a second beak. Put them down.",
        "They were never yours.",
    ],
    [
        "Your mind is a pond with too many reflections.",
        "Swim until the water stills; what remains",
        "looking back at you will be the real one.",
    ],
    [
        "Not all quiet is emptiness.",
        "Some of it is you, finally",
        "listening to yourself.",
    ],
    [
        "You are not behind. You are a goose:",
        "your timing is your own,",
        "and so is your honk.",
    ],
    [
        "Ask yourself the question you keep avoiding.",
        "You already know the answer;",
        "you simply didn't like it.",
    ],
    [
        "In a few weeks you will wonder",
        "why you worried about this.",
        "Be like the goose: it has seen this before.",
    ],
    [
        "The noise in your head is not your voice.",
        "It is the crowd. Go inside",
        "for a while.",
    ],
    [
        "The road you fear to walk",
        "has been walking you all along.",
        "Stop hiding from it.",
    ],
    [
        "A part of you already knows what to do.",
        "The other part wants a snack and a nap.",
        "Both are valid.",
    ],
]

# The sassy goose, introspective edition: eyes closed in contemplation,
# one brow raised with attitude, a thought bubble doing the thinking,
# webbed feet planted firmly on the answer.
GOOSE = r"""
         .--------------.
         |  hmph.       |
         |  pondering.. |
         '-------,------'
                \
                 \
                  \
                     ~
                   .-~~~~~~-.
                  /  __      \
                 (  --   -    )
                  \    /\    /
                   \   \/    /
                    '-.___.-'
                      |  |
                      |  |
                .-----|  |----.
               /              \
              /                \
             /                  \
            |                    |
             \                  /
              \                /
               \              /
                '-.________.-'
                   |      |
                   |      |
                  _|      |_
                 /__\    /__\
                /____\__/____\
""".strip("\n")

GOOSE_CAPTION = "* hmph. the future is a pond. stop shouting into it. *"

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

INNER_WIDTH = 56  # columns between the side borders
QUOTE_INDENT = 4  # left indent for the fortune text

TITLE_FLOURISH = "*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~*~"


def _center(text: str) -> str:
    """Center a line within the inner width (truncating if too long)."""
    return text.center(INNER_WIDTH)[:INNER_WIDTH]


def _divider() -> str:
    """A full-width divider line between the fortune and the goose."""
    left = INNER_WIDTH // 2 - 1
    right = INNER_WIDTH - left - 1
    return "-" * left + "*" + "-" * right


def _box(content: list[str]) -> str:
    """Wrap content lines in an ASCII border."""
    top = "+" + "=" * INNER_WIDTH + "+"
    bottom = "+" + "-" * INNER_WIDTH + "+"
    rows = [top]
    for line in content:
        if len(line) > INNER_WIDTH:
            raise ValueError(f"line wider than the border: {line!r}")
        rows.append("|" + line.ljust(INNER_WIDTH) + "|")
    rows.append(bottom)
    return "\n".join(rows)


def build_fortune(lines: list[str], when: str) -> str:
    """Render the full bordered fortune for one pronouncement."""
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
        _center("F O R T U N E   O F   P E N S I N A"),
        _center(TITLE_FLOURISH),
        "",
        _center("~ the sassy goose ~"),
        _center("~ keeper of the still crystal pond ~"),
        _center(f"mood: {MOOD}"),
        "",
        _center("She is looking inward. This is on purpose."),
        "",
    ]
    content.extend(" " * QUOTE_INDENT + line for line in quote)
    content.extend(
        [
            "",
            " " * (QUOTE_INDENT + 2) + f"— {ORACLE_NAME}, still thinking",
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
            _center(f"cast upon {when} by the still crystal pond"),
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
        "# \U0001FABF Fortune of the Introspective Goose\n\n"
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
