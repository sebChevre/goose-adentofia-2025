#!/usr/bin/env python3
"""generate_fortune.py — a fortune from Grumpina.

Grumpina the Third, Keeper of the Grumpy Crystal Ball, is a fictional
goose fortune teller in a deeply GRUMPY mood. Each run picks a random
sassy pronouncement, renders it inside an ASCII border (the fortune on
top, a divider, then the sassy goose underneath), and writes the result
to ``fortune.md`` in the current directory.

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
# Persona (grumpy mood)
# ---------------------------------------------------------------------------

ORACLE_NAME = "Grumpina the Third"
ORACLE_TITLE = "Keeper of the Grumpy Crystal Ball"
MOOD = "grumpy"

# Grumpy, sassy pronouncements. Three lines each; delivered like a bill
# of lading, not a blessing.
FORTUNES: list[list[str]] = [
    [
        "You are asking me the same question again.",
        "The answer has not changed. Neither has my patience.",
        "Tsk. Next.",
    ],
    [
        "What you are avoiding will find you.",
        "It is not a ghost. It is a deadline.",
        "Both are worse when ignored, so be kind to it.",
    ],
    [
        "A favor will come from someone who is bad at asking.",
        "You know who it is. I know who it is.",
        "Say yes once, so I do not have to say it again.",
    ],
    [
        "Money is coming. Modest. Not the lottery.",
        "Do not ask for more; the ball is smearing",
        "and frankly so am I. It is a long day.",
    ],
    [
        "Your heart will be warmed by an unexpected kindness.",
        "It will not last long. I have seen a thousand of them.",
        "Enjoy it while it is warm. That is all you get.",
    ],
    [
        "You will be right about something today.",
        "My feathers know before the crystal ball does.",
        "But you are not saying it. I will find out.",
    ],
    [
        "The thing you lost is in the last place you look.",
        "It was there all along, waiting on your pride.",
        "I am a goose, not a cleaning service. Good luck.",
    ],
    [
        "The journey you postpone will finally come.",
        "Bring water. Bring snacks. Bring some dignity.",
        "I am a goose, but even I have standards.",
    ],
]

# The sassy goose, grumpy edition: speech bubble full of attitude,
# angry eyes, folded wings on hips, webbed feet, done.
GOOSE = r"""
             .----------------.
             | hmph. tsk.     |
             | read your mind.|
             '--------,-------'
                          \
                           \
               .-~~~~~~~-.
              / >o<  >o< \
              |  |____|  |
               \  \__/  /
                '-.______.'
           ,-------'  '-------,
           /     .~~~~~~~.      \
          |     |         |     |
          |     |         |     |
           \     '~~~~~~~'     /
            '.___       ___. '
                \  \   /  /
                --V   V--
""".strip("\n")

GOOSE_CAPTION = "* hmph. the future is what it is. stop asking. *"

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
    bottom = "+" + "-" * INNER_WIDTH + "-"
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
        _center("F O R T U N E   O F   G R U M P I N A"),
        _center(TITLE_FLOURISH),
        "",
        _center("~ the sassy goose ~"),
        _center("~ keeper of the grumpy crystal ball ~"),
        _center(f"mood: {MOOD}"),
        "",
        _center("She does not look at you. This is on purpose."),
        "",
    ]
    content.extend(" " * QUOTE_INDENT + line for line in quote)
    content.extend(
        [
            "",
            " " * (QUOTE_INDENT + 2) + f"— {ORACLE_NAME}, who could not care less",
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
            _center(f"cast upon {when} by the grumpy crystal ball"),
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
        "# \U0001FABF Fortune of the Grumpy Goose\n\n"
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
