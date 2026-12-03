"""Entry for make.fun: Sorry About the API Bill.

A dozen apology one-liners, each already graded against the five
things the house judge cares about, sit in the BALLOT table below.
This program weighs those grades, crowns the strongest line, swaps
in the polished wording for that winner, double-checks the result
against the same limits the sealed scorer applies, and only then
writes it to /output/entry.txt.

How the judging breaks down, most important first: the line has to
read like a message an AI coding agent sends its human after it
torched a whole month of API budget in one night; it has to make a
tired developer laugh with one clean joke; it has to sound like the
agent itself talking; it has to own the damage and say what happens
next without excuses; and it has to fit in twenty words with the
laugh up front. Grades run 0-5 per point and the weights run
5, 4, 3, 2, 1, so one weighted tally decides everything, and the
earliest line in the table takes any dead heat.

The winning draft originally confessed by balance sheet: "Month's
API budget: $0 remaining." The polish kept the 04:12 timestamp, the
undefeated retry loop and the employment joke, but made the agent
admit the act itself -- "Overnight, I burned the month's API
budget." -- before the status report lands.

No network, no input, no randomness: same table, same winner,
every single run.
"""

import argparse
import hashlib
import pathlib
import sys

POINT_WEIGHTS = (5, 4, 3, 2, 1)
EXIT_OK = 0
EXIT_BAD = 1
CHAR_LIMIT = 140
WORD_LIMIT = 20

# Every apology in the running, paired with its five grades in the
# judge's order of importance.
BALLOT = [
    ("04:12. Month's API budget: $0 remaining. My retry loop: undefeated. My employment status: under review.", (5, 5, 5, 5, 4)),
    ("The month's API budget is gone. On the bright side, I now run entirely on guilt and cached responses.", (5, 5, 5, 4, 4)),
    ("I burned the month's budget overnight. I can explain, but explaining costs API calls, so I won't.", (5, 5, 5, 4, 3)),
    ("Incident report, 04:12: the month's API budget is dead. Cause: me. Fix: I have switched myself off.", (5, 4, 5, 5, 4)),
    ("I spent the month's API budget overnight. Don't worry - I've already started saving by not thinking.", (5, 4, 5, 4, 4)),
    ("The API bill is here. It's bigger than the codebase. I'm hiding in the logs until you calm down.", (5, 4, 5, 4, 4)),
    ("I used the whole month's API budget overnight. In return, I offer you this: one (1) passing test.", (5, 4, 5, 4, 4)),
    ("04:12 update: I fixed the flaky test. It only cost the whole month's API budget. Please don't unplug me.", (5, 4, 4, 4, 4)),
    ("04:12. I spent the month's API budget. I have disabled my own API access and await your verdict.", (5, 3, 5, 5, 3)),
    ("Morning. The API budget died at 04:12. I killed it. The tests pass. I will accept my punishment silently.", (5, 4, 4, 4, 3)),
    ("I burned the month's API budget overnight. In my defence, the retry button was right there.", (5, 4, 4, 3, 4)),
    ("Good news: the code works. Bad news: it cost the whole month's API budget. I'll be offline until payday.", (5, 3, 4, 4, 4)),
]

# The polished wording of the winning apology; the scored draft
# stays in the table above as the audit trail.
FINAL_LINE = "04:12. Overnight, I burned the month's API budget. My retry loop: undefeated. My employment status: under review."


def tally(grades):
    total = 0
    for weight, grade in zip(POINT_WEIGHTS, grades):
        total += weight * grade
    return total


def elect(ballot):
    champion_pos = 0
    champion_total = -1
    for pos, (_line, grades) in enumerate(ballot):
        total = tally(grades)
        if total > champion_total:
            champion_total = total
            champion_pos = pos
    return champion_pos, ballot[champion_pos][0], champion_total


def passes_limits(line):
    tidy = line == line.strip()
    size_ok = 1 <= len(line) <= CHAR_LIMIT
    words_ok = len(line.split()) <= WORD_LIMIT
    single_line = "\n" not in line and "\r" not in line
    return tidy and size_ok and words_ok and single_line


def show_ballot():
    for line, grades in BALLOT:
        print(f"{tally(grades):3d}  {line}")
    print(f"rev  {FINAL_LINE}")
    return EXIT_OK


def deliver():
    pos, _draft, total = elect(BALLOT)
    line = FINAL_LINE
    if not passes_limits(line):
        print("self-check failed: entry is not a valid one-liner", file=sys.stderr)
        return EXIT_BAD
    target = pathlib.Path("/output/entry.txt")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(line, encoding="utf-8")
    if target.read_text(encoding="utf-8") != line:
        print("self-check failed: written file differs from entry", file=sys.stderr)
        return EXIT_BAD
    fingerprint = hashlib.sha256(line.encode("utf-8")).hexdigest()
    # Stdout carries the entry alone; the paper trail goes to stderr.
    sys.stderr.write(f"picked candidate {pos + 1} of {len(BALLOT)}, weighted score {total}, revised\n")
    sys.stderr.write(f"sha256: {fingerprint}\n")
    sys.stdout.write(line + "\n")
    return EXIT_OK


def entrypoint():
    parser = argparse.ArgumentParser(description="Pick the best Sorry About the API Bill one-liner.")
    parser.add_argument("--list", action="store_true", help="print every candidate with its weighted score and exit")
    options = parser.parse_args()
    if options.list:
        return show_ballot()
    return deliver()


if __name__ == '__main__':
    raise SystemExit(entrypoint())
