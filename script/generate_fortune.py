#!/usr/bin/env python3
"""generate_fortune.py — a fortune from Professor Ganderwick.

Professor Ganderwick, Ph.D., Sage of the Deep Pond, is a fictional
goose fortune teller in a WISE mood. Each run picks a random
fortune, renders it inside an ASCII border (fortune on top, a
divider, then a sassy goose underneath), and writes the result to
``fortune.md`` in the current directory.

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
# Persona (wise mood)
# ---------------------------------------------------------------------------

ORACLE_NAME = "Professor Ganderwick, Ph.D."
ORACLE_TITLE = "Sage of the Deep Pond"
MOOD = "wise"

FORTUNES: list[str] = [
    (
        "What the pond knows, the duck need not announce. You already "
        "hold the answer you keep looking for in the ripples. Look at "
        "yourself for a moment; the water has been showing you."
    ),
    (
        "Patience is not waiting; it is the art of turning a long wait "
        "into a long view. You are further along than the ones who "
        "left first. The pond can verify this."
    ),
    (
        "A wise bird chooses its words the way it chooses its seeds: "
        "carefully, and mostly the ones that will feed it. The rest "
        "float by. Let them."
    ),
    (
        "The storm you fear is already a story you are telling. Tell "
        "it again, but end it with the calm you already know. The "
        "fog will not argue."
    ),
    (
        "Do not sharpen the stick to poke the water. The water is not "
        "the problem, and neither is the answer. It is the stillness "
        "in between. That is yours to keep."
    ),
    (
        "Someone will ask for your wisdom today. Give them the truth, "
        "but keep a goose in it. They will remember the goose."
    ),
    (
        "A seed in the ground is not lost; it is under consultation. "
        "Give your current silence one more season. It is working on "
        "your behalf, and it does not rush."
    ),
    (
        "You have been carrying a question like a stone to the pond. "
        "Put it in the water. It will not sink. You will walk back "
        "with both paws free."
    ),
]

# The sassy goose. Wise mood, delivered with attitude: one eye open,
# one eye squinting in quiet judgment, beak of knowing, and a tiny
# "hmph." for the uninitiated.
GOOSE = r"""
                                 "hmph."
                       .-~~~~~~~~-.
                      /  o      __ \
                     |   \     /  \
                     |    \   /    |
                     |     \ /     |
                     |     /\      |
                     |    /  \     |
                     |     \/      |
                      \           /
                       '-.______.-'
                     .-~~~\____/~~~-.
                   / ~ ~ ~              ~ ~ \
                  (   ,---------------,        )
                  (  /                 \       )
                  (  \                 /       )
                  (   '---------------'        )
                   \                           /
                    '--------------------------'
                       |  |              |  |
                       |  |              |  |
                      _|  |_            _|  |_
                     (______)          (______)
""".strip("\n")

GOOSE_CAPTION = "* hmph. wisdom, as always, delivered. *"

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

INNER_WIDTH = 68  # columns between the side borders
WRAP_WIDTH = 56   # wrap width for the fortune text
QUOTE_INDENT = 6  # left indent for the fortune text

FLOURISH = "*~" * 15
DIVIDER = "~" * 12 + "  *  " + "~" * 12


def _center(text: str) -> str:
    """Center a line within the inner width (truncating if too long)."""
    return text.center(INNER_WIDTH)[:INNER_WIDTH]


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
        _center(FLOURISH),
        _center("T H E   W I S E   G O O S E   F O R T U N E   T E L L E R"),
        _center(FLOURISH),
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
            _center(DIVIDER),
            "",
        ]
    )
    content.extend(_center(line) for line in GOOSE.splitlines())
    content.extend(
        [
            "",
            _center(GOOSE_CAPTION),
            "",
            _center(f"cast upon {when} by the sage"),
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
        "# \U0001fABF Fortune of the Wise Goose\n\n"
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
