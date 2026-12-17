#!/usr/bin/env python3
"""Generate a sarcastic fortune from Barbara Von Featherbottom,
the Sassy Goose Fortune Teller.

The fortune is rendered as ASCII art: an ASCII border around the
whole thing, the fortune up top, a divider, and a sassy goose
drawn in ASCII below it. The result is written to ./fortune.md in
the current directory. If fortune.md already exists, it is first
moved into ./old/.
"""

import random
import shutil
import textwrap
from datetime import datetime
from pathlib import Path
from typing import List, Optional

FORTUNE_FILE = Path("fortune.md")
OLD_DIR = Path("old")

TEXT_WRAP = 60  # wrap width for the fortune text

FORTUNES = [
    "You will be successful this week. The stars have confirmed it, "
    "which is impressive, because the stars do not usually bother "
    "confirming anything.",
    "A small windfall approaches. It is a coupon for ten percent off "
    "an item you did not need. You will use it. I can see that "
    "already, and I am a goose.",
    "Someone is thinking about you right now. Specifically, they are "
    "thinking about how you hold your fork. Change nothing. It is "
    "working, and you are not that subtle.",
    "A significant stranger will enter your life. They will be in a "
    "queue. You will both pretend not to notice each other. "
    "Classic, honestly.",
    "Your luck is about to turn. Do not panic, do not make plans, "
    "and do not wear anything bright. The universe finds bright "
    "presumptuous, and the universe keeps score.",
    "A major decision looms. The stars say yes. The moon says "
    "'whatever, you will do it anyway.' The moon has more "
    "experience than the stars, so file that under useful.",
    "Wealth is on the horizon. The horizon is far away, mostly "
    "water, and currently occupied by other people's wealth. Plan "
    "accordingly.",
    "This month brings true love. It will be self-love, which is "
    "the only kind that does not require a second goose. You are "
    "welcome.",
    "Avoid a costly mistake this week. Easy: do what you were going "
    "to do anyway. Since you were going to do it anyway, this "
    "advice cost you nothing, and it will save you everything.",
    "A long-awaited opportunity arrives. It will look suspiciously "
    "like a Tuesday. Embrace the Tuesday. The Tuesday, in turn, "
    "will not be thrilled, but it will accept your thanks.",
    "You will be asked for your opinion. Give a short one. The "
    "stars cannot stress-test what you will say, and frankly, they "
    "do not care, and neither should you.",
    "An enemy will be defeated. It will be the snooze button. This "
    "is the war. Win it, and the rest of your morning will be "
    "legendary, in a small way.",
]

# A sassy goose: tilted head, one eye squinted in disdain,
# beak set, standing smugly in a very small pond.
GOOSE = r"""
                         ( hmph )
                       .-~~~~~~-.
                      (  o      - )
                       \    __  /
                        \  (()) /
                         '.___.-'
                          |    |
                          |    |
                         /|    |\
                        /  |  |  \
                       /   |  |   \
                      /  .------.  \
                     /  /        \  \
                    |  |   ~~~   |  |
                    |  |         |  |
                    |  \________/  |
                     \             /
                      '-.........-'
                          |    |
                          |    |
                         _|    |_
                        (o)    (o)
                 ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~
"""


def archive_previous() -> Optional[Path]:
    """Move an existing fortune.md into ./old/ and return its new path."""
    if not FORTUNE_FILE.exists():
        return None
    OLD_DIR.mkdir(exist_ok=True)
    dest = OLD_DIR / FORTUNE_FILE.name
    if dest.exists():
        stamped = FORTUNE_FILE.stem + "-" + datetime.now().strftime("%Y%m%d-%H%M%S")
        dest = OLD_DIR / (stamped + ".md")
    shutil.move(str(FORTUNE_FILE), str(dest))
    return dest


def build_content() -> List[str]:
    """Assemble the fortune text lines (without the outer border)."""
    fortune = random.choice(FORTUNES)
    cast = datetime.now().strftime("%Y-%m-%d %H:%M")

    bar = "*" * 43
    tilde = "~" * 41
    lines: List[str] = []

    lines.append("")
    lines.append(bar)
    lines.append("*" + "THE SASSY GOOSE".center(41) + "*")
    lines.append("*" + "FORTUNE TELLER".center(41) + "*")
    lines.append(bar)
    lines.append("")
    lines.append("             Barbara Von Featherbottom")
    lines.append("          Sassy by nature, psychic by accident")
    lines.append("    (credentials: one pond, two ducks, zero regrets)")
    lines.append("")
    lines.append("               Cast on " + cast)
    lines.append("        (readings are final, refunds are a myth)")
    lines.append("")
    lines.append("   " + tilde)
    lines.append("   YOUR FORTUNE FOR TODAY")
    lines.append("   " + tilde)
    lines.append("")

    wrapped = textwrap.wrap(fortune, TEXT_WRAP) or [fortune]
    for i, chunk in enumerate(wrapped):
        if i == 0:
            lines.append('   "' + chunk)
        elif i == len(wrapped) - 1:
            lines.append("   " + chunk + '"')
        else:
            lines.append("   " + chunk)
    lines.append("")

    lines.append("~*~*~*~*~*~*~*~*~*~*~*~  ( hmph )  ~*~*~*~*~*~*~*~*~*~*~*~*~*~")
    lines.append("")
    lines.extend(GOOSE.strip("\n").splitlines())
    lines.append("")
    lines.append("      - Barbara, who saw your future and found it")
    lines.append('        "surprisingly adequate."')
    lines.append("")
    return lines


def frame(lines: List[str]) -> str:
    """Wrap the content in a full ASCII border, centering every line."""
    inner = max(len(line) for line in lines) + 4
    top = "+" + "=" * inner + "+"
    body = ["|" + line.center(inner) + "|" for line in lines]
    return "\n".join([top] + body + [top]) + "\n"


def main() -> None:
    archived = archive_previous()
    text = frame(build_content())
    FORTUNE_FILE.write_text(text, encoding="utf-8")

    print(text)
    note = "[ fortune written to " + str(FORTUNE_FILE)
    if archived is not None:
        note += " (previous version archived to " + str(archived) + ")"
    note += " ]"
    print(note)


if __name__ == "__main__":
    main()
