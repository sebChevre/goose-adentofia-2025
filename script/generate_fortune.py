#!/usr/bin/env python3
"""Generate a fortune from Madame Gander, a fictional fortune teller
in a grumpy mood.

The output is a visually appealing ASCII-art fortune (title, grumpy
fortune text, a divider, and a sassy honking goose) inside an ASCII
border, written to fortune.md in the current directory. If fortune.md
already exists, it is moved into ./old/ (with a timestamp) before the
new file is created.
"""

from __future__ import annotations

import random
import shutil
import textwrap
from datetime import datetime
from pathlib import Path

FORTUNE_TELLER = "Madame Gander"
MOOD = "grumpy"
INNER_WIDTH = 50  # inner width of the ASCII border box

FORTUNES = [
    "Fine. FINE. I will do it. Your future is foggy, which is convenient, "
    "because I am too grumpy to read it properly. Someone you trust will "
    "betray you. An opportunity comes from the southeast. You will eat too "
    "many oysters. Do not ask me to repeat this.",
    "Oh, wonderful, another one. Listen closely: a tall stranger in a blue "
    "hat will bring you mild trouble. Money found is not money kept. And "
    "yes, your cat has been plotting against you for months. I did not make "
    "this up; I am merely the messenger. And the messenger is annoyed.",
    "I am not getting up, but since you are standing there: a journey you "
    "planned for spring will be delayed. A buried secret will come to light. "
    "A gift you did not order arrives on a Tuesday. You are welcome. Do not "
    "mention this.",
    "Last one today, and I am billing you in honks. You will meet someone "
    "with your name. An old argument will resurface. Read everything before "
    "you sign it. Now leave my pond, please.",
    "I did NOT wake up for this. But: a small betrayal is hidden inside a "
    "large favor. Wear something other than yellow; the universe is running "
    "low. And when a goose stares at you, it is thinking of you. It is "
    "always thinking of you. It is me. I am always thinking of you. Move along.",
]

SIGNATURES = [
    "- Madame Gander (that's the last one today)",
    "- Old Gander. Knocking on the door does not work.",
    "- Madame Gander. The tea is cold. So am I.",
    "- Gander the Grumpy. Honk if you understand.",
]

CLOSERS = [
    "Now get out of my pond.",
    "I am going back to sleep.",
    "Do not test me.",
    "HNNK.",
]

GOOSE = r"""
               HNNK!
              /
             /
      \__  __/
     .-'    '-.
    ( o    o )
     \   __   /
       \  V  /
         \__/
         |  |
         |  |
         |  |
       /~~~~~~\
      /  ~~~~~~  \
     / ~~~~~~~~~~ \
      \ ~~~~~~~ /
       \______/
         |  |
         |  |
        _|  |_
       (__)  (__)
"""


def _fortune_lines(fortune: str) -> list[str]:
    """Wrap the fortune text in quotes for display."""
    wrapped = textwrap.wrap(fortune, width=44)
    if len(wrapped) == 1:
        return [f'"{wrapped[0]}"']
    out = [f'"{wrapped[0]}']
    out += wrapped[1:-1]
    out.append(f'{wrapped[-1]}"')
    return out


def _group_block(lines: list[str]) -> list[str]:
    """Normalize a group of art lines to the same width so the
    relative alignment of the ASCII art survives centering."""
    width = max(len(line) for line in lines)
    return [line.ljust(width) for line in lines]


def build_fortune_art(fortune: str, date_str: str) -> str:
    """Assemble the bordered ASCII-art fortune block."""
    signature = random.choice(SIGNATURES)
    closer = random.choice(CLOSERS)
    divider = ("* " * (INNER_WIDTH // 2)).strip()

    lines: list[str] = [
        "",
        "*  F O R T U N E   O F   T H E   D A Y  *",
        "",
        f"told by {FORTUNE_TELLER} | mood: {MOOD}",
        date_str,
        "",
    ]
    lines += _group_block(_fortune_lines(fortune))
    lines += ["", divider, ""]
    lines += _group_block(GOOSE.strip("\n").splitlines())
    lines += [""]
    lines += textwrap.wrap(signature, width=INNER_WIDTH)
    lines += textwrap.wrap(closer, width=INNER_WIDTH)
    lines += [""]

    border = "+" + "-" * INNER_WIDTH + "+"
    framed = [border]
    framed += ["|" + line.center(INNER_WIDTH) + "|" for line in lines]
    framed.append(border)
    return "\n".join(framed)


def archive_if_exists(target: Path) -> Path | None:
    """Move target into ./old/ with a timestamp if it exists."""
    if not target.exists():
        return None
    old_dir = target.parent / "old"
    old_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = old_dir / f"fortune-{stamp}.md"
    n = 1
    while dest.exists():
        dest = old_dir / f"fortune-{stamp}-{n}.md"
        n += 1
    shutil.move(str(target), str(dest))
    return dest


def main() -> int:
    now = datetime.now()
    fortune = random.choice(FORTUNES)
    art = build_fortune_art(fortune, now.strftime("%A, %B %d, %Y"))

    markdown = (
        "# Fortune of the Day\n\n"
        f"*Consulted {FORTUNE_TELLER} on {now:%Y-%m-%d %H:%M} "
        f"- mood: {MOOD}.*\n\n"
        "```\n"
        f"{art}\n"
        "```\n"
    )

    target = Path.cwd() / "fortune.md"
    archived = archive_if_exists(target)
    if archived is not None:
        print(f"Moved existing fortune to {archived}")

    target.write_text(markdown, encoding="utf-8")
    print(markdown)
    print(f"Fortune written to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
