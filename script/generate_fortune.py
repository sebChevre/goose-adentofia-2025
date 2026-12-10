#!/usr/bin/env python3
"""generate_fortune.py — a fortune from an introspective fortune teller.

Pensina the Seventh, Keeper of the Still Crystal Pond, is a fictional
goose fortune teller in a deeply INTROSPECTIVE mood. Each run picks a
random introspective (but sassy) pronouncement and renders it inside an
ASCII border:

    +============================================+
    |            the fortune (on top)            |
    |  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~|
    |                 a sassy goose              |
    +--------------------------------------------+

The result is written to ``fortune.md`` in the current directory. If a
``fortune.md`` already exists there, it is first moved into an ``old/``
folder (timestamped) and a fresh fortune is written in its place.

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

ORACLE_NAME = "Pensina the Seventh"
ORACLE_TITLE = "Keeper of the Still Crystal Pond"
MOOD = "introspective"

# Introspective, sassy pronouncements. Each is a short reflective piece,
# delivered like a pond stilling — not a sermon.
FORTUNES: list[str] = [
    "You have been rehearsing the same argument with a mirror.\n"
    "The mirror is bored. Be kinder to your own reflection.",
    "The answer you keep circling is not locked away.\n"
    "It is watching you from the other side of the glass.",
    "A part of you has already left.\n"
    "The rest of you is still packing.\n"
    "Both are allowed to be slow.",
    "You call it hesitation. It is actually listening.\n"
    "Keep listening — the noise will tire first.",
    "The question is not the door. The question is the window.\n"
    "Stop knocking. Start looking.",
    "In a year you will find this worry was a draft,\n"
    "not the final copy. File it accordingly.",
    "Your inner critic has strong opinions about your posture.\n"
    "Show it the pond. It will drown them.",
    "You are not behind schedule. You are a goose:\n"
    "your timing is your own, and so is your honk.",
]

# Sassy one-liners the goose mutters from beneath the fortune.
CAPTIONS: list[str] = [
    "hmph. the future can wait in line like everyone else.",
    "I have read ten thousand reflections. Yours is still the most dramatic.",
    "the pond does not rush. neither, today, should you.",
    "stop asking me. I ask myself, and I get 'hmph' back too.",
    "inward, dear one. the answer is in. it is also annoyed.",
]

# The sassy goose, introspective edition:
# stern brows over narrowed eyes, flat beak, folded wing,
# a thought bubble doing the thinking, and one leg bent
# out of pure attitude.
GOOSE = r"""
                    .---------.
                   /   hmph.   \
                   |   inward? |
                    '---------'
                     ~
               .-----------.
              |  \     /  |
              |  o     o  |
               \    --   /
                '-......-'
                  |  |
                  |  |
           .-----------------.
          /                 \
         |     .--------.    |
        |    /            \   |
        |    '------------'   |
         |                    |
          \                  /
           '-~~~~~~~~~~~~~~~-'
              |           |
              |            \
              |             \
             (____)        (______)
""".strip("\n")

# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

INNER_WIDTH = 60  # columns between the side borders
FLOURI = "*~" * 30  # exactly INNER_WIDTH characters


def _center(text: str) -> str:
    """Center a line within the inner width (truncating if too long)."""
    return text.center(INNER_WIDTH)[:INNER_WIDTH]


def _divider() -> str:
    """Divider line between the fortune (above) and the goose (below)."""
    left = INNER_WIDTH // 2 - 1
    right = INNER_WIDTH - left - 1
    return "~" * left + "*" + "~" * right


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


def build_fortune(text: str, caption: str, when: str) -> str:
    """Render the full bordered fortune for one pronouncement."""
    content: list[str] = [
        "",
        _center(FLOURI),
        _center("T H E   F O R T U N E"),
        _center(FLOURI),
        "",
        _center("~ a reading from ~"),
        _center(f"{ORACLE_NAME}"),
        _center(f"~ {ORACLE_TITLE} ~"),
        _center(f"mood: {MOOD}"),
        "",
    ]

    # The fortune, wrapped to fit the border, in quotes, indented from
    # the left (4 spaces + room for the quotes).
    lines = textwrap.wrap(text, width=INNER_WIDTH - 10)
    for i, line in enumerate(lines):
        prefix = '" ' if i == 0 else "   "
        suffix = ' "' if i == len(lines) - 1 else ""
        content.append(" " * 4 + prefix + line + suffix)

    content.extend(
        [
            "",
            _center(f"~ {ORACLE_NAME}, still thinking ~"),
            "",
            # Divider between the fortune (above) and the goose (below).
            _center(_divider()),
            "",
        ]
    )

    # The sassy goose, below the divider.
    content.extend(_center(line) for line in GOOSE.splitlines())
    content.extend(
        [
            "",
            _center(f"* {caption} *"),
            "",
            _center(f"cast on {when} by the still crystal pond"),
            "",
        ]
    )
    return _box(content)


def main() -> None:
    if len(sys.argv) > 1:
        random.seed(int(sys.argv[1]))

    now = datetime.now()
    when = now.strftime("%Y-%m-%d %H:%M")

    box = build_fortune(
        random.choice(FORTUNES), random.choice(CAPTIONS), when
    )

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
