#!/usr/bin/env python3
"""generate_fortune.py -- the daily reading of the Wise Goose Oracle.

Generates a fortune from a fictional fortune teller with a *wise*
mood: Madame Honksworth, a goose who has been reading the pond
leaves (and tea leaves, on the side) for as long as anyone can
remember, and who will tell you exactly what she thinks of you
while doing it.

The reading is rendered as ASCII art: the fortune sits at the top
of the card, a decorative divider separates it from a sassy goose
(raised brow, open honking bill, puffed chest, webbed feet), and
the whole card is wrapped in an ASCII border.

The result is written to ``fortune.md`` in the current directory.
If a ``fortune.md`` already exists there, it is first moved into
the ``old/`` folder (timestamped if that name is already taken)
and a fresh file is created.

Usage:
    python3 generate_fortune.py
"""

from __future__ import annotations

import os
import random
import shutil
import textwrap
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# The oracle: a fictional fortune teller with a wise (and sassy) mood
# ---------------------------------------------------------------------------

FORTUNE_TELLER = (
    "Madame Honksworth",
    "Wise Goose, Reader of Pond and Tea Leaves",
)

FORTUNES = [
    "You have been avoiding the truth like a cat avoids the bathtub. "
    "It will not keep waiting for you.",

    "A door you closed with feeling will open with interest. "
    "Go back; you have outgrown the grudge.",

    "The moon has been keeping your secret. "
    "It finds you, on the whole, manageable.",

    "You will soon be told no. "
    "The universe is not refusing you; it is pacing the story.",

    "Someone is quietly on your side. "
    "They have been for longer than you would like to admit.",

    "Your plans are fine. Your confidence is not. "
    "Bring both of them to the table.",

    "A small kindness you gave away will return wearing a bigger hat. "
    "Do not gloat.",

    "The answer you seek is already in your pocket. "
    "You have simply forgotten to read it.",

    "Fortune favors the patient. "
    "The impatient may apply, but expect a waiting room.",

    "You are wiser than you look and luckier than you act. "
    "Work on the second.",

    "A decision you postponed has been doing laps to stay in shape. "
    "Face it before it starts pull-ups.",

    "You will soon meet an old idea in new clothes. "
    "Recognize it; it was always yours.",
]

SIGNOFFS = [
    "the tea leaves were dramatic, as always. so were you. hmph.",
    "read from the pond. the pond, unusually, agreed with me.",
    "a reading, not a suggestion. wisdom is final. hmph.",
    "the crystal ball said hmph; the moon said yes. the moon wins.",
    "delivered with affection, a raised eyebrow, and one honk.",
    "as the reeds decreed. the reeds do not care what you think of this.",
]

# ---------------------------------------------------------------------------
# The sassy goose: raised brow, open honking bill, puffed chest, webbed feet.
# All rows share one column grid -- do not realign them independently.
# ---------------------------------------------------------------------------

GOOSE_ART = [
    "         .----.",
    "    /\\  (_     )",
    "   /  \\ (o     )",
    "         \\____/",
    "         |    |",
    "         |    |",
    "         |    |",
    "         |    |",
    "         |    |",
    "         |    |",
    "        .------------------------~",
    "       /                         \\",
    "      /                           \\",
    "     |      .--------.            \\",
    "     |     (        )             \\",
    "     |      '--------'            \\",
    "      \\                           /",
    "       \\_________________________/",
    "              |  |        |  |",
    "              |  |        |  |",
    "             _|__|        |__|",
]

# ---------------------------------------------------------------------------
# Layout helpers
# ---------------------------------------------------------------------------

INNER_WIDTH = 48   # content width between the frame's pipes
TEXT_WIDTH = 44    # wrap width for the fortune text


def _edge() -> str:
    return "+" + "=" * INNER_WIDTH + "+"


def _frame_row(content: str = "") -> str:
    return "|" + content.ljust(INNER_WIDTH) + "|"


def _fit(text: str, width: int = INNER_WIDTH) -> list[str]:
    """Center a piece of text, wrapping it if it does not fit in one row."""
    if len(text) <= width:
        return [text.center(width)]
    return [line.center(width) for line in textwrap.wrap(text, width=width - 2)]


def _divider() -> str:
    """Divider line between the fortune and the sassy goose."""
    tag = "~*~"
    left = (INNER_WIDTH - len(tag)) // 2
    right = INNER_WIDTH - len(tag) - left
    return "+" + "-" * left + tag + "-" * right + "+"


def _indent_block(lines: list[str], width: int = INNER_WIDTH) -> list[str]:
    """Left-pad a multi-line block as a unit so its column grid survives."""
    stripped = [line.rstrip() for line in lines]
    pad = max(0, (width - max(len(line) for line in stripped)) // 2)
    return [" " * pad + line for line in stripped]


def _wrap_fortune(text: str) -> list[str]:
    lines = textwrap.fill(text, width=TEXT_WIDTH).splitlines()
    lines[0] = '"' + lines[0]
    lines[-1] += '"'
    return lines


# ---------------------------------------------------------------------------
# Document assembly
# ---------------------------------------------------------------------------


def build_document(fortune_text: str, signoff: str, stamp: str) -> str:
    name, title = FORTUNE_TELLER

    # Section 1: the wise fortune (on top)
    fortune_section = [
        "",
        *_fit(f"~ {name} ~"),
        *_fit(f"~ {title} ~"),
        *_fit(f"foreseen {stamp} -- mood: wise"),
        "",
        *_indent_block(_wrap_fortune(fortune_text)),
        "",
    ]

    # Section 2: the sassy goose (below the divider)
    goose_section = [
        "",
        *_indent_block(GOOSE_ART),
        "",
        *_fit(f'"{signoff}"'),
        "",
    ]

    rows = [_edge()]
    rows += [_frame_row(line) for line in fortune_section]
    rows.append(_divider())
    rows += [_frame_row(line) for line in goose_section]
    rows.append(_edge())

    return (
        "# The Wise Goose Fortune\n"
        "\n"
        f"*{stamp} -- {name}, {title} -- mood: wise*\n"
        "\n"
        "```text\n"
        + "\n".join(rows)
        + "\n```\n"
    )


# ---------------------------------------------------------------------------
# File management
# ---------------------------------------------------------------------------


def archive_existing(path: str, file_stamp: str) -> str | None:
    """Move an existing fortune.md into ./old/. Returns the destination."""
    if not os.path.exists(path):
        return None
    old_dir = os.path.join(os.path.dirname(path) or ".", "old")
    os.makedirs(old_dir, exist_ok=True)
    dest = os.path.join(old_dir, "fortune.md")
    if os.path.exists(dest):
        dest = os.path.join(old_dir, f"fortune_{file_stamp}.md")
    shutil.move(path, dest)
    return dest


def main() -> None:
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%A, %B %d, %Y")
    file_stamp = now.strftime("%Y%m%d_%H%M%S")

    fortune = random.choice(FORTUNES)
    signoff = random.choice(SIGNOFFS)
    document = build_document(fortune, signoff, stamp)

    out_path = os.path.join(os.getcwd(), "fortune.md")
    archived = archive_existing(out_path, file_stamp)

    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(document)

    print(document)
    print(f"Wrote {out_path}")
    if archived:
        print(f"Previous fortune archived to {archived}")


if __name__ == "__main__":
    main()
