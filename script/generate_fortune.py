#!/usr/bin/env python3
"""generate_fortune.py — a fortune from Madame Ganderella.

Madame Ganderella, Third of her name, Oracle of the Foggy Pond, is a
fictional fortune teller of an introspective and mildly sassy
disposition. Each run gandered up a random fortune from the fog,
renders it inside an ASCII border with a sassy goose drawn beneath
the words, and writes the result to ``fortune.md`` in the current
directory.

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
import textwrap
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Persona
# ---------------------------------------------------------------------------

ORACLE_NAME = "Madame Ganderella"
ORACLE_TITLE = "Third of her name, Oracle of the Foggy Pond"

FORTUNES: list[str] = [
    (
        "The pond shows you watching yourself watching yourself, and "
        "neither of you is impressed. This is the point. You never "
        "needed the approval of the one you keep imitating."
    ),
    (
        "A question you have been circling for weeks will surface "
        "tonight, wearing your own face. Answer it gently. It is not "
        "lost; it is only tired of being ignored, and it holds no "
        "grudge."
    ),
    (
        "Your energy this week is sixty percent 'fine, really' and "
        "forty percent quietly plotting. The stars approve of the "
        "plotting. The stars disapprove of the 'fine, really.' "
        "It shows."
    ),
    (
        "You are holding a thought so long it has become a habit. "
        "Set it down for one afternoon and watch what grows in the "
        "space. Water grows, of course. I am a pond. I know these "
        "things."
    ),
    (
        "The fog shows a version of you from last year, still "
        "waiting for an apology. Tell the fog it is not coming, "
        "then keep walking. The fog knows. The fog is not crying; "
        "that is condensation."
    ),
    (
        "There is a small, true thing about yourself you have not "
        "yet said out loud. The moon says it is lighter than you "
        "think. The moon has said this about everything for four "
        "billion years and is usually right."
    ),
    (
        "Your aura has the pattern of someone who apologizes to "
        "furniture. You may stop. The furniture is not keeping "
        "score. I have kept the score for you. It is zero. "
        "You are ahead."
    ),
    (
        "A door you forgot you closed is about to open. Walk "
        "through with your head up, your wings tucked, and the "
        "expression of someone who always knew this would happen. "
        "It is working."
    ),
    (
        "The cards say: 'you are the thing you keep wondering "
        "about.' They are a little dramatic, but they are right. "
        "Be kind to it. It has been waiting in the pond a while, "
        "and it is getting thirsty."
    ),
    (
        "This week you will be right about something small, and no "
        "one will notice. It still counts. The pond counts "
        "everything. The pond keeps a ledger, and as of this "
        "moment, you are ahead."
    ),
]

# The goose. Sassy: half-lidded eyes, fluffed feathers, and one leg
# raised (the other one is a lie, and she is very proud of it).
GOOSE = r"""
                 __
              .-~~~~-.
             ( -    - )
             (  \__/  )
              \  ~~  /
               |    |
               |    |
        ,~~~~+--------+~~~~,
        ( ~ ~ ~ ~ ~ ~ ~ ~  )
        ( ~ ~ ~ ~ ~ ~ ~ ~  )
        '~~~~~~~ ~~~~~~~~~~'
               ||
               ||
              _||_
              ~ ~ ~ ~
""".strip("\n")

GOOSE_CAPTION = "* the goose is not crying; it is fog *"

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

INNER_WIDTH = 68  # columns between the side borders
WRAP_WIDTH = 56   # wrap width for the fortune text
QUOTE_INDENT = 6  # left indent for the fortune text

FLOURISH = "*~" * 20
DIVIDER = "-" * 22 + " *" + "-" * 22


def _center(text: str) -> str:
    """Center a line within the inner width (truncating if too long)."""
    return text.center(INNER_WIDTH)[:INNER_WIDTH]


def _box(content: list[str]) -> str:
    """Wrap content lines in an ASCII border."""
    bar = "+" + "=" * INNER_WIDTH + "+"
    rows = [bar]
    for line in content:
        if len(line) > INNER_WIDTH:
            raise ValueError(f"line wider than the border: {line!r}")
        rows.append("|" + line.ljust(INNER_WIDTH) + "|")
    rows.append(bar)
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
        _center("THE FOGGY POND ORACLE"),
        _center(FLOURISH),
        "",
        _center("~ a fortune gandered up by ~"),
        _center(ORACLE_NAME),
        _center(ORACLE_TITLE),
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
            _center(f"cast upon {when} by the fog"),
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
        "# \U0001fABF Fortune from the Foggy Pond\n\n"
        f"*{ORACLE_NAME}, {ORACLE_TITLE} — cast on {when}*\n\n"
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
