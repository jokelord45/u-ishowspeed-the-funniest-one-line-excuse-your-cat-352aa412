#!/usr/bin/env python3
"""Write one funny line: the cat's excuse for knocking it over.

The program keeps a small pool of candidate excuses written for this
bounty, scores each one with a simple heuristic (concrete detail,
unapologetic cat voice, a twist, and a quotable length), then writes
the winner to /output/entry.txt (falling back to ./output/entry.txt
when /output is not writable, e.g. during local testing).
"""

import os
import stat

MAX_CHARS = 280

CANDIDATES = [
    "I didn't knock your mug off the table; I promoted it to floor mug, "
    "and honestly the promotion suits it.",
    "Gravity was loitering under the table again, so I handed it your "
    "vase and walked away like a witness who saw nothing.",
    "It was sitting in my sunbeam wearing your favorite mug as a "
    "disguise, so technically I evicted a trespasser, not your coffee.",
    "I tapped it once for science, twice because the first tap got "
    "applause from gravity, and now your plant lives downstairs.",
    "Your glass was blocking my 3 p.m. sunbeam and making eye contact, "
    "so I relocated it to the floor with no forwarding address.",
    "I didn't knock your mug off the table; I evicted it from my "
    "sunbeam, and gravity, my loyal landlord, handled the move and "
    "kept the deposit.",
    "It was in my sunbeam, at paw height, during my shift, so I "
    "signed its relocation paperwork with one tap and let gravity "
    "deliver the news.",
    "I only tapped it to check whether it still believed in gravity, "
    "and it converted so fast the floor is still applauding.",
]

# Words that signal concrete, cat-specific detail rather than a
# generic excuse.
CONCRETE = ("sunbeam", "mug", "vase", "gravity", "floor", "table",
            "paw", "coffee", "plant", "glass")
# Phrases that carry the unapologetic cat voice.
VOICE = ("I didn't", "technically", "honestly", "my sunbeam",
         "saw nothing", "no forwarding")
# Twist markers: a reframe in the second half of the line.
TWIST = ("promoted", "evicted", "relocated", "witness", "downstairs",
         "disguise", "landlord", "paperwork", "converted", "applauding")


def score(line):
    """Heuristic score: concrete detail + voice + twist, minus bloat."""
    low = line.lower()
    points = 0
    points += 2 * sum(word in low for word in CONCRETE)
    points += 3 * sum(phrase.lower() in low for phrase in VOICE)
    points += 3 * sum(word in low for word in TWIST)
    # Quotable lines land fast; penalise anything over ~140 chars.
    if len(line) > 140:
        points -= (len(line) - 140) // 20
    return points


def pick(candidates):
    valid = [c for c in candidates
             if 1 <= len(c) <= MAX_CHARS and "\n" not in c and c.strip()]
    if not valid:
        raise ValueError("no valid candidate line")
    return max(valid, key=score)


def write_entry(line):
    for directory in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(directory, exist_ok=True)
            path = os.path.join(directory, "entry.txt")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(line + "\n")
            os.chmod(path, 0o644)
            return path
        except OSError:
            continue
    raise OSError("could not write entry.txt anywhere")


def main():
    line = pick(CANDIDATES)
    # Gate self-check: one English line, 1-280 chars, no links.
    assert 1 <= len(line) <= MAX_CHARS, len(line)
    assert "\n" not in line and "http" not in line.lower()
    path = write_entry(line)
    mode = stat.S_IMODE(os.stat(path).st_mode)
    print(f"wrote {len(line)} chars to {path} (mode {mode:04o})")
    print(line)


if __name__ == "__main__":
    main()
