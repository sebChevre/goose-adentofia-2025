#!/usr/bin/env python3
"""Generate a fortune from Grumpilda, a fictional fortune teller with a grumpy mood.

The fortune is rendered as visually appealing ASCII art inside an ASCII
border: the fortune text on top, a divider, then a sassy goose below it.
The result is written to ``fortune.md`` in the current directory. If
``fortune.md`` already exists, it is moved into ``./old/`` (with a
timestamp) before the new file is created.
"""

from __future__ import annotations

import random
import shutil
import textwrap
from datetime import datetime
from pathlib import Path

TELLER = "Grumpilda the Grumpy Goose"
MOOD = "grumpy"
OUT_PATH = Path("fortune.md")
OLD_DIR = Path("old")

INNER_WIDTH = 52          # inner width of the ASCII border box
FORTUNE_WRAP = 48         # line width for the wrapped fortune text

FORTUNES = [
    "An opportunity will come from the southeast, wrapped in a minor "
    "inconvenience and a lecture. A journey you kept postponing will bill "
    "you for the time you spent avoiding it. Wear something other than "
    "yellow; the universe is running low. Do not ask me to repeat this.",
    "Love is on the horizon. It is four hundred miles away, and it is "
    "raining. You will cross paths with someone who knows exactly what you "
    "said last Tuesday, and they are not happy about it. Neither, honestly, "
    "am I.",
    "A tall stranger in a blue hat will bring you mild trouble. Your cat "
    "has been plotting against you for months, and I confess I agree with "
    "the cat. Money found is not money kept, and I am not the one to hold "
    "it. Next.",
    "Beware: a small inconvenience will ruin a good day. That is all I can "
    "tell you. My tea is getting cold and I will not go deeper for anyone "
    "who does not bring me a treat. If you must linger, bring the treat.",
    "A great treasure awaits you. It is under the sofa, it has been there "
    "for months, and it is not moving. Neither are you. A buried secret "
    "will come to light, and you will be annoyed at your own memory. Hmph.",
    "You have a gift that will open a door. The door is a closet; the gift "
    "is subtle. A journey you have not planned is already being planned by "
    "someone else. And if a goose is staring at you, it is thinking of you. "
    "It is me. Move along.",
    "Money will come to you. Not today. Possibly. Maybe. This week's "
    "greatest triumph will be putting up with someone, and it is not me. I "
    "must stress that, though. The pond is calm, which I am choosing to "
    "interpret as a sign. I am going back to sleep.",
    "Someone you trust will tell you the truth, at the worst possible "
    "moment, in a voice you will not forget. Wear something other than red; "
    "it has caused a scene twice this week. A kind word will arrive wrapped "
    "in a grumpy one. You are welcome. Do not mention this.",
]

SIGNATURES = [
    "- Grumpilda. The tea is cold. So am I.",
    "- Grumpilda the Grumpy Goose, fortune teller (reluctantly certified).",
    "- Old Grumpilda. The pond is small and my patience is smaller.",
    "- Grumpilda. I did this in honor of my day off.",
]

OMENS = [
    "omen: a goose that does not blink",
    "omen: a ruffle of feathers, aimed directly at you",
    "omen: one pointed HONK, followed by silence",
    "omen: the pond is calm; the goose is less so",
]

CLOSERS = [
    "HNNK.",
    "*the goose leaves you on read*",
    "honk if you were going to do something about this.",
]

# Sassy goose: squinting eyes, flat beak, "hmph." speech bubble, folded
# wings, webbed feet. Column-aligned ASCII art.
GOOSE = r"""
                 .---.      |_________|
                / .-. \     | hmph.   |
               |  > <  |    |_________|
               |   =   |         \
                \_____/
                  |  |
                  |  |
             .----+--+-.
            /            \
            |   \     /  |
            |    \   /   |
            |    '---'   |
            \            /
                |    |
                |    |
               _|    |_
              (__)  (__)
"""


def block(lines: list[str]) -> list[str]:
    """Left-pad a fixed-width art block to a common width so that
    centering the whole block keeps the art's internal alignment."""
    width = max(len(line) for line in lines)
    return [line.ljust(width) for line in lines]


def quote_wrap(text: str) -> list[str]:
    """Wrap fortune text in quotes for display."""
    wrapped = textwrap.wrap(text, width=FORTUNE_WRAP)
    out: list[str] = []
    for i, chunk in enumerate(wrapped):
        if i == 0:
            chunk = '"' + chunk
        if i == len(wrapped) - 1:
            chunk = chunk + '"'
        out.append(chunk)
    return out


def build_content_lines(
    fortune: str,
    omen: str,
    signature: str,
    closer: str,
    date_str: str,
    fortune_no: int,
) -> list[str]:
    """Assemble the inner lines of the fortune card, in order:
    header, fortune, divider, goose, footer."""
    lines: list[str] = [
        "",
        "* F O R T U N E   O F   T H E   D A Y *",
        "",
        f"told by {TELLER} | mood: {MOOD}",
        f"{date_str} | fortune no. {fortune_no}",
        omen,
        "",
    ]
    lines += quote_wrap(fortune)
    lines += [
        "",
        "~" * INNER_WIDTH,
        "",
    ]
    lines += block(GOOSE.strip("\n").split("\n"))
    lines += [
        "",
        "* the goose, who is not pleased to be consulted *",
        "",
        signature,
        closer,
        "",
    ]
    return lines


def frame(lines: list[str]) -> str:
    """Wrap content lines in an ASCII border."""
    for line in lines:
        if len(line) > INNER_WIDTH:
            raise ValueError(f"line too wide for border ({len(line)} > {INNER_WIDTH}): {line!r}")
    edge = "+" + "-" * INNER_WIDTH + "+"
    framed = [edge]
    framed += ["|" + line.center(INNER_WIDTH) + "|" for line in lines]
    framed.append(edge)
    return "\n".join(framed)


def archive_existing(target: Path) -> Path | None:
    """Move an existing fortune file into ./old/ with a timestamp.

    Returns the archive destination, or None if there was nothing to move.
    """
    if not target.exists():
        return None
    OLD_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = OLD_DIR / f"fortune-{stamp}.md"
    n = 1
    while dest.exists():
        dest = OLD_DIR / f"fortune-{stamp}-{n}.md"
        n += 1
    shutil.move(str(target), str(dest))
    return dest


def main() -> int:
    now = datetime.now()
    fortune = random.choice(FORTUNES)
    signature = random.choice(SIGNATURES)
    omen = random.choice(OMENS)
    closer = random.choice(CLOSERS)
    fortune_no = now.timetuple().tm_yday  # day of the year

    content = build_content_lines(
        fortune,
        omen,
        signature,
        closer,
        now.strftime("%A, %B %d, %Y"),
        fortune_no,
    )
    art = frame(content)

    markdown = (
        "# Fortune of the Day\n\n"
        f"*Consulted {TELLER} on {now:%Y-%m-%d %H:%M} - mood: {MOOD}.*\n\n"
        "```\n"
        f"{art}\n"
        "```\n"
    )

    target = Path.cwd() / OUT_PATH
    archived = archive_existing(target)
    if archived is not None:
        print(f"Archived existing fortune to {archived}")

    target.write_text(markdown, encoding="utf-8")
    print(markdown)
    print(f"Fortune written to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
