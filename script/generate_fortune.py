#!/usr/bin/env python3
"""generate_fortune.py -- the daily reading of the Sassy Goose Oracle.

Generates a fortune from a fictional fortune teller with a *poetic*
mood. The reading is set in ASCII art: the fortune sits at the top of
the card, a sassy goose (raised brow, side-eye, pointed bill, and a
little "hmph." speech bubble) stands below a decorative divider, and
the whole card is wrapped in an ASCII border.

The result is written to ``fortune.md`` in the current directory. If a
``fortune.md`` already exists there, it is first moved into the
``old/`` folder (timestamped if that name is already taken) and a
fresh file is created.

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
# The oracle: fictional fortune tellers with a poetic mood
# ---------------------------------------------------------------------------

FORTUNE_TELLERS = [
    ("Madame Vane of the Willows", "Reader of Reeds and Regrets"),
    ("The Poet of the Low Pond", "Keeper of the Murmuring Ball"),
    ("Sister Quill of the Reeds", "Prophet of Plume and Rain"),
    ("The Lark of the Marsh", "Singer of Small, Certain Joys"),
]

FORTUNES = [
    "What you have lost is not gone. It folded itself into the wind, "
    "and the wind, being patient, will return it -- wearing your face.",

    "A door you forgot is opening. It creaks the way honest things "
    "creak, but it opens all the same.",

    "The moon keeps a ledger of your small kindnesses. It is nearly "
    "balanced; keep writing, and it will overflow.",

    "You are walking through a draft of your own life. The final "
    "version is kinder than this one.",

    "Rain is coming for the garden you forgot. Even the forgotten "
    "grow, if the rain is patient.",

    "Someone will hum a song that belongs to you. Do not chase it. "
    "Songs that find you are already yours.",

    "The road you fear bends where you cannot see. It bends, like all "
    "good roads, toward home.",

    "Your shadow has been practicing courage in the dark. In the "
    "morning you will notice how tall it stands.",

    "A small, certain joy waits behind the day you think is heavy. "
    "Heavy days only carry things.",

    "The stars have written your name on the back of a cloud. Soon, "
    "someone who needs to find you will read it.",
]

SIGNOFFS = [
    "read from the water; the water was smug about it. hmph.",
    "written in the sky, smudged by a wing. you're welcome.",
    "delivered by a goose, because the mail has been on strike since noon.",
    "as the reeds decreed. the reeds do not care what you think of this.",
    "the crystal ball said 'hmph'; the moon said 'yes'. the moon wins.",
    "a reading, not a suggestion. hmph. mostly.",
]

# ---------------------------------------------------------------------------
# The sassy goose: raised brow, side-eye, pointed bill, and an "hmph."
# All rows share one column grid -- do not realign them independently.
# ---------------------------------------------------------------------------

GOOSE_ART = [
    "              .------------.",                       # crown of the head
    "             /            \\",                       # forehead
    "              |       _  |",                         # raised brow (sassy)
    "              |      >   |    ,--------.",           # side-eye + bubble top
    "              |        />>>~  / hmph.  \\",          # pointed bill + bubble
    "               \\        >>>   '--------'",           # chin + bubble base
    "              \\          /",                          # jaw
    "                |  |",                                 # neck
    "                |  |",
    "                |  |",
    "        .  ~~~~      .",                              # body top (fluffy)
    "       /              \\",
    "      |                |",
    "     |                  |",
    "    |                    |",
    "     \\                  /",
    "      \\                /",
    "       '              '",
    "        '------------'",
    "         (__)    (__) ",                             # feet
]

# ---------------------------------------------------------------------------
# Layout helpers
# ---------------------------------------------------------------------------

INNER_WIDTH = 52   # content width between the frame's pipes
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


def build_document(fortune_text: str, teller: tuple[str, str],
                   signoff: str, stamp: str) -> str:
    name, title = teller

    # Section 1: the poetic fortune (on top)
    fortune_section = [
        "",
        *_fit(f"~ {name} ~"),
        *_fit(f"~ {title} ~"),
        _fit(f"foreseen {stamp}")[0],
        "",
        *_indent_block(_wrap_fortune(fortune_text)),
        "",
        *_fit(f"~ {name}, {title} ~"),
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
        "# The Sassy Goose Oracle\n"
        "\n"
        f"*{stamp} -- {name}, {title}*\n"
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
    stamp = now.strftime("%Y-%m-%d")
    file_stamp = now.strftime("%Y%m%d_%H%M%S")

    fortune = random.choice(FORTUNES)
    teller = random.choice(FORTUNE_TELLERS)
    signoff = random.choice(SIGNOFFS)
    document = build_document(fortune, teller, signoff, stamp)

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
