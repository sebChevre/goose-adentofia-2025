#!/usr/bin/env python3
"""Generate a fortune from Marigold, a fictional fortune teller with an
introspective mood.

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

TELLER = "Marigold the Introspective Goose"
MOOD = "introspective"
OUT_PATH = Path("fortune.md")
OLD_DIR = Path("old")

INNER_WIDTH = 64          # inner width of the ASCII border box
FORTUNE_WRAP = 60         # line width for the wrapped fortune text

FORTUNES = [
    "The question you keep asking the world is one you already answered. "
    "You are not looking for the answer; you are looking for permission. "
    "It is granted, and it was always yours. Put the question down before "
    "it starts nesting in your chest.",
    "There is a version of you that stopped answering the phone years "
    "ago. She has been sitting in your hallway ever since, waiting for an "
    "apology that is not coming. You may hang up now. I will not tell her "
    "I said anything. I am a goose, after all. We do not gossip. We do "
    "occasionally honk about it, but that is different.",
    "You are not broken. You are composting. There is a difference. What "
    "you are breaking down is becoming exactly what the next season of "
    "you will feed on. Be patient with the process. Compost does not make "
    "a sound, and that is the point.",
    "The person you are most afraid of becoming is the one you have been "
    "avoiding becoming. She has your face and, I am told, better posture. "
    "Say hello. She has been trying for a long time, and she is tired of "
    "waiting on the inside of the mirror. So am I, though I will not "
    "admit that out loud.",
    "You will find what you are looking for on the third day of next "
    "week, at the exact moment you stop looking. The universe operates "
    "that way. Also: you are overthinking this. I am a goose and I have "
    "noticed. I have noticed a great deal about you, and most of it is "
    "fine. The rest is also fine. It is all fine. Stop circling.",
    "A quiet voice inside you is trying to tell you something, and you "
    "keep raising the television. You cannot drown it forever; it is the "
    "only voice that will not lie to you, which is precisely why you keep "
    "raising the television. Lower the volume. It is going to say the "
    "truth, and then it is going to go back to being quiet, because that "
    "is what honest things do.",
    "You are not behind. You are not behind. You are holding yourself to "
    "a timetable written by people who never had to carry what you carry. "
    "The path you are on is yours; it has your footprints in it and your "
    "hesitations, which are its best features. Keep walking. Stop checking "
    "the clock. The clock does not know you. I do, and I say it is early.",
    "The thing you dislike most about yourself is the thing you dislike "
    "in others. It is a feature, not a flaw. It is the part of you that "
    "has been protecting you, poorly but faithfully. Thank it. Then tell "
    "it the new rules. It will not like the new rules. Neither will you. "
    "You will both be fine. I have seen worse ponds.",
]

SIGNATURES = [
    "- Marigold. I am going to go think about this some more.",
    "- Marigold. (She is looking at you, inwardly.)",
    "- Marigold. The pond is quiet. So, eventually, are you.",
    "- Marigold. I reread that fortune three times. Keep it.",
]

OMENS = [
    "omen: the goose has been staring into the middle distance",
    "omen: a feather drifted off, and she did not retrieve it",
    "omen: the pond is reflecting more than usual today",
    "omen: one slow blink, aimed directly at your insides",
    "omen: she rehearsed this fortune and kept the second draft",
]

CLOSERS = [
    "*the goose returns to her thoughts, mid-sentence*",
    "*a long, inward-facing stare*",
    "*she is still thinking. you are not required to think back.*",
    "*hmph. inwardly.*",
]

# Sassy goose: sassy side-eye, flat beak, "hmph." speech bubble, folded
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
        "* the goose, lost in thought (but sassy about it) *",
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
