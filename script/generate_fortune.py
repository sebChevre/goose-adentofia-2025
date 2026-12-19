#!/usr/bin/env python3
"""generate_fortune.py — an introspective fortune from a fictional fortune teller.

Renders a fortune as visually appealing ASCII art:

  * an ASCII border wrapping the whole thing
  * the fortune text up top
  * a divider
  * a sassy goose (the teller's spirit animal / office pet) below it

The output is written to fortune.md in the current directory. If fortune.md
already exists, it is moved into ./old/ (with a timestamp suffix so no
previous reading is ever overwritten) before the new one is written.
"""

import os
import random
import shutil
import textwrap
from datetime import datetime

# ---------------------------------------------------------------------------
# The teller
# ---------------------------------------------------------------------------

TELLER_NAME = "Barbara Von Featherbottom"
TELLER_MOTTO = "Introspective by nature, sassy by accident."
TELLER_CREDENTIALS = "(credentials: one pond, zero regrets, a mild distrust of horoscopes)"

# Introspective fortunes — reflective, a little self-aware, a lot of sass.
FORTUNES = [
    "A door you left open in your mind will let something back in tonight. "
    "You already know what it is. You just named it something else so you "
    "wouldn't have to look at it. Look.",
    "You are not as inconsistent as you believe. You are a person in several "
    "seasons, all at once. Stop auditing the seasons. Let it rain.",
    "Someone is about to misread your kindness as weakness. Let them. "
    "You were never doing it for their review.",
    "The thought you keep replaying at 2 a.m. is not a problem. "
    "It is a message you wrote to yourself and forgot to open. "
    "Open it. It says: 'you're doing fine, you overthinker.'",
    "You will be asked to explain yourself again this week. "
    "The answer you actually want to give is true. "
    "The one you rehearse is just safer. This time, choose the true one. "
    "The other one has been rehearsing alone for years. Let it retire.",
    "A small, quiet thing you did for someone a long time ago is still "
    "compounding. You did not notice because you never expected interest. "
    "You were expecting a bill. It is not a bill.",
    "You do not need more discipline. You need fewer arguments with "
    "yourself. Every time you negotiate with your future self, "
    "you lose twice: once for the excuse, once for the regret. "
    "Settle the case. Both sides are you.",
    "The mirror is not your enemy. It is just very on time. "
    "Whatever you are becoming is already there, "
    "standing behind your reflection, waiting for you to acknowledge the promotion.",
    "You will avoid a conversation for the third time. The second time "
    "was practice. This one is the audition. Go in soft, speak straight. "
    "You have been a good listener for years — someone deserves the same.",
    "Somewhere between 3 and 4 p.m., a thought will hit you that is not "
    "yours. It belongs to an older, braver you who has already finished "
    "this chapter. Write it down before it walks away. It does not visit often.",
]

# ---------------------------------------------------------------------------
# The sassy goose (ASCII art) — long neck, judgey eye, smug beak,
# one eyebrow raised, standing on purpose.
# ---------------------------------------------------------------------------

GOOSE = r"""
                __
              .----.
             / o  \__
             \   /   ( hmph )
              \__/
              |  |
              |  |
             _/  \_
            /      \
           /        \
          /          \
         |            |
         |            |
          \          /
           \        /
            \______/
              |  |
              |  |
             _|  |_
            (o)   (o)
"""

DIVIDER = "· · · ─────────────── ✦ ─────────────── · · ·"


def wrap_centered(text, width):
    """Wrap text and center each resulting line to `width`."""
    lines = textwrap.wrap(text, width=width) or [""]
    return [line.center(width) for line in lines]


def build_box(inner_lines, width):
    """Wrap pre-centered lines in a double-line ASCII border."""
    width += 4  # 2 left pad + 2 right pad
    top = "╔" + "═" * width + "╗"
    bottom = "╚" + "═" * width + "╝"
    rows = [top]
    for line in inner_lines:
        content = line.ljust(width)
        rows.append("║ " + content + " ║")
    rows.append(bottom)
    return rows


def assemble(fortune, when):
    """Build the full framed fortune as a list of lines."""

    inner_width = 52
    lines = []
    lines.append("".center(inner_width))
    lines.append("✦ · · · · · · · · · · · · · · · · · · · · · · ✦".center(inner_width))
    lines.append("T H E   S A S S Y   G O O S E   O R A C L E".center(inner_width))
    lines.append("".center(inner_width))
    lines.append(TELLER_NAME.center(inner_width))
    lines.append(TELLER_MOTTO.center(inner_width))
    lines.append(TELLER_CREDENTIALS.center(inner_width))
    lines.append("".center(inner_width))
    lines.append(f"~ Cast on {when} ~".center(inner_width))
    lines.append("(readings are final; refunds are a myth)".center(inner_width))
    lines.append("".center(inner_width))
    lines.append("~ · ~ · ~ · ~ · ~ · ~ · ~ · ~ · ~ · ~ · ~".center(inner_width))
    lines.append("Y O U R   F O R T U N E".center(inner_width))
    lines.append("~ · ~ · ~ · ~ · ~ · ~ · ~ · ~ · ~ · ~ · ~".center(inner_width))
    lines.append("".center(inner_width))

    # The fortune, wrapped and centered.
    lines += wrap_centered(fortune, 46)

    lines.append("".center(inner_width))

    # The divider between the fortune and the sassy goose.
    lines.append(DIVIDER.center(inner_width))
    lines.append("".center(inner_width))

    # The sassy goose, centered as a block (preserving its internal
    # alignment — centering each line individually would shear the art).
    goose_lines = GOOSE.strip("\n").split("\n")
    goose_block = max(len(l) for l in goose_lines)
    block_pad = max((inner_width - goose_block) // 2, 0)
    for goose_line in goose_lines:
        lines.append(" " * block_pad + goose_line.ljust(goose_block))

    lines.append("".center(inner_width))
    lines.append("( hmph. that's all you're getting.)".center(inner_width))
    lines.append("".center(inner_width))
    return lines


def archive_existing(path):
    """Move an existing fortune.md into ./old/ with a timestamp suffix."""
    if not os.path.exists(path):
        return None
    old_dir = os.path.join(os.path.dirname(path) or ".", "old")
    os.makedirs(old_dir, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = os.path.join(old_dir, f"fortune-{stamp}.md")
    # Never clobber a previous archive (two runs in the same second).
    counter = 1
    while os.path.exists(dest):
        dest = os.path.join(old_dir, f"fortune-{stamp}-{counter}.md")
        counter += 1
    shutil.move(path, dest)
    return dest


def main():
    fortune = random.choice(FORTUNES)
    when = datetime.now().strftime("%Y-%m-%d %H:%M")

    out_path = os.path.join(os.getcwd(), "fortune.md")
    archived = archive_existing(out_path)

    content_lines = assemble(fortune, when)
    inner_width = max(len(l) for l in content_lines)
    box = build_box(content_lines, inner_width)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(box) + "\n")

    print(f"Fortune written to {out_path}")
    if archived:
        print(f"Previous fortune archived to {archived}")


if __name__ == "__main__":
    main()
