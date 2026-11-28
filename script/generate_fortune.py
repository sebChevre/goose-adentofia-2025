#!/usr/bin/env python3
"""generate_fortune.py -- the daily reading of the Grumpy Goose Oracle.

Generates a fortune from a fictional fortune teller with a *grumpy*
mood, drawn in ASCII art together with a sassy goose (the fortune sits
above the goose, separated by a divider). The whole card is wrapped in
an ASCII border and written to ``fortune.md`` in the current directory.

If ``fortune.md`` already exists, it is moved into the ``old/`` folder
(timestamped if that name is already taken) before the new file is
created.

Usage:
    python3 generate_fortune.py
"""

from __future__ import annotations

import os
import random
import shutil
import textwrap
from datetime import datetime, timezone

# --------------------------------------------------------------------------
# The oracle: a fictional fortune teller with a deeply grumpy mood
# --------------------------------------------------------------------------

FORTUNE_TELLERS = [
    ("Grumpina the Goose", "Fortune Teller (Extremely)"),
    ("Madame Hiss", "Reader of Feathers, Fates, and Grievances"),
    ("The Curmudgeon of the Marsh", "Keeper of the Unenthusiastic Crystal Ball"),
    ("Baroness Quackington", "Fortune Teller, Reluctantly"),
]

FORTUNES = [
    "A great opportunity flies your way. You will miss it, as usual. "
    "I am a bird, not a therapist, but this is concerning.",

    "Someone is thinking about you. It is not with love. I checked the "
    "crystals, twice, and I do not have time for this.",

    "Wealth is approaching. Specifically: a small refund you keep "
    "ignoring. That is your sign to stop being like that.",

    "You will have a wonderful day. Tomorrow. Tomorrow is where all the "
    "good days are, apparently.",

    "A long-lost friend will reappear. You will pretend not to notice "
    "them. This is a pattern, and I am documenting patterns.",

    "Your good luck has been temporarily suspended pending review. "
    "Please hold. No, you may not speak. I do not care.",

    "You will be surrounded by love. And by people who want things from "
    "you. Mostly the latter, per your standard procedure.",

    "The future is bright. Like a streetlamp you refuse to look at. "
    "Very bright. Directly in your eyes.",

    "A goose is watching you. It is me. Put the bread down. We are not "
    "having a conversation about the bread.",

    "You will find the courage to do the thing. It will be a different "
    "thing. It will be fine. You will complain about it anyway.",
]

SIGNOFFS = [
    "hmph. you're welcome.",
    "don't mention it. i wasn't helping.",
    "i'm billing you for this. hmpf.",
    "that's all. go away now.",
    "the crystals said 'hmph'. so hmph.",
    "next. no, there is no next. you're welcome.",
]

# --------------------------------------------------------------------------
# The sassy goose: raised brow, side-eye, pointed bill, and an "hmph."
# All rows share one column grid -- do not realign them independently.
# --------------------------------------------------------------------------

GOOSE_ART = [
    "               .--------.",                        # top of head
    "              /          \\",                      # head slope
    "              |       _  |",                      # raised brow
    "              |      >   |    ,------.",          # side-eye + speech bubble
    "              |        />>>~ / hmph.  \\",        # beak + bubble text
    "               \\        >>>  '--------'",        # chin + bubble base
    "              \\          /",                      # jaw
    "                |  |",                            # neck
    "                |  |",
    "                |  |",
    "        .  ~~~~      .",                           # body top (fluffy)
    "       /              \\",
    "      |                |",
    "     |                  |",
    "    |                    |",
    "     \\                  /",
    "      \\                /",
    "       '              '",
    "        '------------'",
    "         (__)    (__) ",                           # feet
]

# --------------------------------------------------------------------------
# Layout helpers
# --------------------------------------------------------------------------

INNER_WIDTH = 52   # content width between the frame's pipes
TEXT_WIDTH = 44    # wrap width for the fortune text


def _edge() -> str:
    return "+" + "=" * INNER_WIDTH + "+"


def _frame_row(content: str = "") -> str:
    return "|" + content.ljust(INNER_WIDTH) + "|"


def _center(text: str) -> str:
    if len(text) > INNER_WIDTH:
        return text[:INNER_WIDTH]
    return text.center(INNER_WIDTH)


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


# --------------------------------------------------------------------------
# Document assembly
# --------------------------------------------------------------------------


def build_document(fortune_text: str, teller: tuple[str, str],
                   signoff: str, stamp: str) -> str:
    name, title = teller
    top = _edge()

    # Section 1: the fortune (grumpy words, on top)
    fortune_section = [
        "",
        _center(f"~ {name} ~"),
        _center(f"~ {title} ~"),
        _center(f"foreseen {stamp}"),
        "",
        *_indent_block(_wrap_fortune(fortune_text)),
        "",
        _center(f'- {name}, {title}'),
        "",
    ]

    # Section 2: the sassy goose (below the divider)
    goose_section = [
        "",
        *_indent_block(GOOSE_ART),
        "",
        _center(f'"{signoff}"'),
        "",
    ]

    rows = [top]
    rows += [_frame_row(line) for line in fortune_section]
    rows.append(_divider())
    rows += [_frame_row(line) for line in goose_section]
    rows.append(top)

    return (
        "# The Grumpy Goose Oracle\n"
        "\n"
        f"*{stamp} -- {name}, {title}*\n"
        "\n"
        "```text\n"
        + "\n".join(rows)
        + "\n```\n"
    )


# --------------------------------------------------------------------------
# File management
# --------------------------------------------------------------------------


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
