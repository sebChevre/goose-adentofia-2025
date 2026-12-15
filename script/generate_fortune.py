#!/usr/bin/env python3
"""Generate a fortune from Sibyl, the wise and sassy goose fortune teller.

The fortune - framed in an ASCII border, with a divider between the
fortune text and the sassy goose - is written to ./fortune.md.
If fortune.md already exists, it is first archived into ./old/.
"""

import random
import shutil
import sys
import textwrap
from datetime import datetime
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

FORTUNE_FILE = Path("fortune.md")
OLD_DIR = Path("old")

INNER_WIDTH = 70      # content width inside the border
FORTUNE_WRAP = 62     # wrap width for the fortune text

TITLE = "T H E   O R A C L E   O F   F E A T H E R S"
SUBTITLE = "Sibyl the Wise Goose - Fortune Teller of the Pond"
MOOD_LINE = "Mood: WISE    (with the sass one deserves)"
DIVIDER = "~" * 20 + "  *  " + "~" * 20
SIGNOFF = "- Sibyl, who has seen a thousand ponds and not one bad omen"

FORTUNES = [
    "A storm will pass by Thursday. The goose who waits beneath the willow keeps its feathers dry; be patient, for the rain is teaching you something you did not ask to learn.",
    "Three people around you hold a truth you need to hear. Listen to the quietest one - they have been waiting a long time, and they will not ask twice.",
    "The door you fear is already open. Walk through it before you talk yourself out of it; fear shrinks the moment you look at it sideways.",
    "A letter will arrive with news that changes nothing and everything. Read it twice - the first time feeds the ego, the second time feeds the soul.",
    "The river does not apologize for flowing. Carry your burdens to it and let the current do the heavy lifting.",
    "You will be wrong about something this week. Good. You will be right about something bigger. Even better.",
    "Money is a bird that lands on open hands, not closed fists. Loosen your grip before you wonder where it went.",
    "Someone will doubt you this month. Remember: even the stars are doubted until they rise.",
    "The path of least resistance is a comfortable swamp. Choose the steep road - the view at the top is worth the blisters.",
    "Greatness is not coming for you; it is the one you already are. Stop waiting for permission and start being annoyingly excellent.",
]

# Sassy goose: monocle for the wisdom, raised brow for the sass,
# standing smugly in her pond.
GOOSE = r"""
                 (hmph.)
            .-~~~~~~-.
           /  /\      \
          | (o)     o  |
           \    ____   /
            '-.____.-'
              \     /
               \   /
                \ /
                / \
              /       \
             /   ~~~~    \
            /   ~~~~~~~    \
           /    ~~~~       \
          /                  \
         /                    \
        /                      \
       /                        \
      /                          \
     /                            \
    /                              \
   /                                \
  /                                  \
 /                                    \
/______________________________________\
                    |      |
                    |      |
 ~~~ ~~~~ ~ ~~~ ~~~ |      | ~~~ ~ ~ ~~~~
~ ~~~~ ~ ~~~ ~ ~~~~ |      | ~~~~ ~ ~ ~~~
 ~~~ ~ ~~~~ ~ ~~~ ~~~~~ ~ ~~~~ ~ ~~~ ~ ~~
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def archive_previous() -> Optional[Path]:
    """Move an existing fortune.md into ./old/ so a fresh one can be written."""
    if not FORTUNE_FILE.exists():
        return None
    OLD_DIR.mkdir(exist_ok=True)
    dest = OLD_DIR / FORTUNE_FILE.name
    if dest.exists():
        dest = OLD_DIR / f"fortune-{datetime.now():%Y%m%d-%H%M%S}.md"
    shutil.move(FORTUNE_FILE, dest)
    return dest


def build_fortune() -> str:
    """Assemble the full bordered fortune text."""
    fortune = random.choice(FORTUNES)
    cast_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    wrapped = textwrap.wrap(fortune, FORTUNE_WRAP) or [fortune]
    fortune_lines = ['  "' + wrapped[0]]
    fortune_lines += ["    " + chunk for chunk in wrapped[1:]]
    fortune_lines[-1] += '  "'

    content = [
        "",
        TITLE,
        "*" * len(TITLE),
        SUBTITLE,
        MOOD_LINE,
        f"Cast on {cast_time}, by the pond",
        "",
        *fortune_lines,
        "",
        DIVIDER,
        "",
        *GOOSE.strip("\n").splitlines(),
        "",
        SIGNOFF,
        "",
    ]

    border = "+" + "=" * (INNER_WIDTH + 2) + "+"
    framed = [border]
    for raw in content:
        framed.append("|" + raw.strip().center(INNER_WIDTH) + "|")
    framed.append(border)
    return "\n".join(framed) + "\n"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> int:
    archived = archive_previous()
    text = build_fortune()
    FORTUNE_FILE.write_text(text, encoding="utf-8")

    print(text)
    note = f"[ fortune saved to {FORTUNE_FILE}"
    if archived is not None:
        note += f"; previous version archived to {archived}"
    note += " ]"
    print(note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
