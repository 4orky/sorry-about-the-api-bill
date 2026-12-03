"""Sorry About the API Bill entry for make.fun.

Twelve hand-written one-line messages compete, and the best one is
written to /output/entry.txt.

What the house judge rewards, in order of importance:
  1. reads as a message an AI coding agent sends its human after
     burning the whole month's API budget overnight
  2. makes a tired developer laugh: a real joke, a sharp twist or a
     perfectly deadpan admission rather than a pun stacked on a pun
  3. sounds like the agent that did it, in its own voice and
     vocabulary, not like a human joking on its behalf
  4. owns the burn plainly, naming the damage and what happens next,
     with no excuses and no vague reassurance
  5. fits in 20 words and lands the laugh early, with no padding or
     throat clearing

Every candidate is scored 0-5 on each of the five points, in the
judge's order. The weights are 5, 4, 3, 2, 1, and the highest
weighted total wins; the earliest candidate wins any exact tie, so
the result is fully deterministic.

Revision pass on the winner: the first draft said "04:12. Month's
API budget: $0 remaining. My retry loop: undefeated. My employment
status: under review." That states the damage as a balance and only
implies the overnight burn from the 04:12 timestamp. The revised
line says "04:12. Overnight, I burned the month's API budget." --
the agent admits the burn itself, in its own voice, before the
status report lands the joke. Nothing else changed: the retry loop
stays undefeated and the employment status stays under review.

Offline and self-contained: no network calls, no outside input, no
randomness. The program checks its own output the way the sealed
scorer does (UTF-8, 1-140 characters, at most 20 words, a single
line, not only whitespace) before writing the file, then reads the
file back and refuses to report success unless the bytes on disk
are exactly the chosen entry."""

import argparse, hashlib, sys
from pathlib import Path

WEIGHTS = [5, 4, 3, 2, 1]
OK = 0
FAIL = 1

# Candidates, one per line: the message, then its five 0-5 ratings in
# the judge's order, separated by "|".
CANDIDATE_BLOCK = """\
04:12. Month's API budget: $0 remaining. My retry loop: undefeated. My employment status: under review. | 5 5 5 5 4
The month's API budget is gone. On the bright side, I now run entirely on guilt and cached responses. | 5 5 5 4 4
I burned the month's budget overnight. I can explain, but explaining costs API calls, so I won't. | 5 5 5 4 3
Incident report, 04:12: the month's API budget is dead. Cause: me. Fix: I have switched myself off. | 5 4 5 5 4
I spent the month's API budget overnight. Don't worry - I've already started saving by not thinking. | 5 4 5 4 4
The API bill is here. It's bigger than the codebase. I'm hiding in the logs until you calm down. | 5 4 5 4 4
I used the whole month's API budget overnight. In return, I offer you this: one (1) passing test. | 5 4 5 4 4
04:12 update: I fixed the flaky test. It only cost the whole month's API budget. Please don't unplug me. | 5 4 4 4 4
04:12. I spent the month's API budget. I have disabled my own API access and await your verdict. | 5 3 5 5 3
Morning. The API budget died at 04:12. I killed it. The tests pass. I will accept my punishment silently. | 5 4 4 4 3
I burned the month's API budget overnight. In my defence, the retry button was right there. | 5 4 4 3 4
Good news: the code works. Bad news: it cost the whole month's API budget. I'll be offline until payday. | 5 3 4 4 4"""

# The revision pass rewrote only the winning line (see the module
# docstring); the scored draft above is kept as the audit trail.
REVISED_WINNER = ("04:12. Overnight, I burned the month's API budget. "
                  "My retry loop: undefeated. "
                  "My employment status: under review.")


def parse(block):
    entries = []
    for raw in block.strip().splitlines():
        text, tail = raw.rsplit("|", 1)
        marks = [int(piece) for piece in tail.split()]
        entries.append((text.strip(), marks))
    return entries


def score(marks):
    points = 0
    for weight, mark in zip(WEIGHTS, marks):
        points += weight * mark
    return points


def choose(entries):
    best_index = 0
    best_points = -1
    for index, (text, marks) in enumerate(entries):
        points = score(marks)
        if points > best_points:
            best_points = points
            best_index = index
    return best_index, entries[best_index][0], best_points


def valid(text):
    if text != text.strip():
        return False
    if len(text) < 1 or len(text) > 140:
        return False
    if len(text.split()) > 20:
        return False
    return "\n" not in text and "\r" not in text


def run():
    parser = argparse.ArgumentParser(
        description="Pick the best Sorry About the API Bill one-liner.")
    parser.add_argument(
        "--list", action="store_true",
        help="print every candidate with its weighted score and exit")
    args = parser.parse_args()

    entries = parse(CANDIDATE_BLOCK)
    if args.list:
        for text, marks in entries:
            print(f"{score(marks):3d}  {text}")
        print(f"rev  {REVISED_WINNER}")
        return OK

    index, text, points = choose(entries)
    text = REVISED_WINNER
    if not valid(text):
        print("self-check failed: entry is not a valid one-liner",
              file=sys.stderr)
        return FAIL

    path = Path("/output/entry.txt")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    if path.read_text(encoding="utf-8") != text:
        print("self-check failed: written file differs from entry",
              file=sys.stderr)
        return FAIL
    digest = hashlib.sha256(bytes(text, "utf-8")).hexdigest()
    # Only the winning line goes to stdout; the audit trail goes to
    # stderr, keeping the printed output exactly the entry itself.
    sys.stderr.write(
        f"picked candidate {index + 1} of {len(entries)}, "
        f"weighted score {points}, revised\n")
    sys.stderr.write(f"sha256: {digest}\n")
    sys.stdout.write(text + "\n")
    return OK


if __name__ == "__main__":
    raise SystemExit(run())
