#!/usr/bin/env python3
"""Generate a fortune from Madame Feathers, a fictional fortune
teller in a wise mood, and save it as ASCII art to fortune.md.

Layout (inside an ASCII border):
  - the fortune text (top)
  - a decorative divider
  - a sassy goose in ASCII art (bottom)

If fortune.md already exists in the current directory, it is moved
into ./old/ (with a timestamp) before the new file is written.
"""

from __future__ import annotations

import random
import shutil
import textwrap
from datetime import datetime
from pathlib import Path

FORTUNE_TELLER = "Madame Feathers"
MOOD = "wise (a little sassy)"
INNER_WIDTH = 56

FORTUNES = [
    "Patience is a virtue, and today the universe has been ordered to deliver a surplus.",
    "A door you once slammed shut will creak open again. Do not peek through it before your coffee.",
    "The pond reflects what you bring to it. Bring kindness, not breadcrumbs.",
    "Your next great idea will arrive precisely while you are ignoring it.",
    "Someone is thinking of you fondly today. It is almost certainly not who you hope.",
    "The stars whisper: hydrate, for the moon has opinions about your posture.",
    "What you seek is closer than the goose that has already judged you.",
    "Tomorrow's worries do not pay your rent, but today gladly accepts your attention.",
    "Walk a little slower; the world is busy rearranging itself in your favor.",
    "Hmmmph. (That was the goose. You will understand later. You always do.)",
]

_GOOSE = r"""
            .--..--.       "hmph.
           / o    - \      You're
          |    __   |     welcome."
           \  '--' /
            '-.__.'
              |  |
              |  |
       .------'  '------.
      /    .--------.    \
     |     '--------'     |
      \    .--------.    /
       '-..__________..-'
          \  /    \  /
           \/      \/
           | |    | |
           '-'    '-'
"""

SASSY_GOOSE = [line.rstrip() for line in _GOOSE.strip("\n").splitlines()]


def _fortune_lines(fortune: str) -> list[str]:
    """Wrap the fortune in quotes for display."""
    wrapped = textwrap.wrap(fortune, width=46)
    out = []
    last = len(wrapped) - 1
    for i, chunk in enumerate(wrapped):
        if len(wrapped) == 1:
            out.append(f'"{chunk}"')
        elif i == 0:
            out.append(f'"{chunk}')
        elif i == last:
            out.append(f'{chunk}"')
        else:
            out.append(chunk)
    return out


def _group_block(lines: list[str], justify: str = "left") -> list[str]:
    """Normalize a group of art lines to a fixed width.

    Keeping every line of a group the same width preserves the
    relative alignment of the ASCII art when the group is later
    centered inside the border.
    """
    width = max(len(line) for line in lines)
    if justify == "center":
        return [line.center(width) for line in lines]
    return [line.ljust(width) for line in lines]


def build_fortune_art(fortune: str) -> str:
    """Assemble the bordered ASCII-art fortune block."""
    divider = "*~" * (INNER_WIDTH // 2)
    lines = [
        "",
        "*  F O R T U N E   O F   T H E   W I S E  *",
        "",
        f"told by {FORTUNE_TELLER} | mood: {MOOD}",
        "",
    ]
    lines += _group_block(_fortune_lines(fortune), justify="center")
    lines += ["", divider, ""]
    lines += _group_block(SASSY_GOOSE)
    lines += ["", '"hmph. You\'re welcome." - the goose', ""]

    width = max(INNER_WIDTH, max(len(line) for line in lines))
    border = "+" + "-" * width + "+"
    framed = [border]
    framed += ["|" + line.center(width) + "|" for line in lines]
    framed.append(border)
    return "\n".join(framed)


def archive_if_exists(target: Path) -> "Path | None":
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
    art = build_fortune_art(fortune)

    markdown = (
        "# Fortune of the Wise\n\n"
        f"*Consulted {FORTUNE_TELLER} on {now:%Y-%m-%d %H:%M} "
        f"- mood: {MOOD}.*\n\n"
        "```\n"
        f"{art}\n"
        "```\n"
    )

    target = Path.cwd() / "fortune.md"
    archived = archive_if_exists(target)
    if archived:
        print(f"Moved existing fortune to {archived}")

    target.write_text(markdown, encoding="utf-8")
    print(markdown)
    print(f"Fortune written to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
