"""One Line Only: The Late-for-Work Excuse — make.fun entry.

Writes one line — the funniest excuse for being late to work — to
/output/entry.txt (or ./output/entry.txt when run locally without
a sandbox /output directory).

Python 3 standard library only. Fully deterministic: no randomness,
no network, no arguments, no environment reads — so the text the
judge grades is exactly the text rehearsed here.
"""

from __future__ import annotations

import os
import sys

# Candidates drafted for this brief (one sentence, a funny excuse
# for being late to work — 1-120 characters, each candidate on a
# different premise, steering clear of the traffic / alarm-clock /
# flat-tire cliches); the winner was picked over the rest:
# 1. "My smart fridge locked itself for a software update and held
#    my lunch hostage until I negotiated its release." (109 chars;
#    the hostage-negotiation punch is strong and lands on the last
#    words, but the setup is wordy and the line reads more like a
#    written joke than something blurted out at the office door.)
# 2. "My cat sat on my laptop, approved three meetings I never
#    agreed to, and I stayed to undo the damage." (100 chars; the
#    cat-approving-meetings image is fresh, but "undo the damage"
#    is a mild punch, and a cat on a keyboard is a familiar trope
#    wearing a new coat.)
# 3. "My neighbour's parrot learned my ringtone, answered my door,
#    and I spent twenty minutes explaining myself to a bird."
#    (116 chars; the most vivid image of the five and a great
#    closing punch, but at 116 characters it is three clauses
#    long and the least tight — it tells a story rather than
#    delivering an excuse.)
# 4. "I got locked in my own bathroom because the smart lock
#    decided I was an intruder in my own home." (96 chars; the
#    excuse, the twist and the punch are the same sentence — you
#    were trapped by your own security, and the punch lands on
#    the last word. WINNER — see below.)
# 5. "My dog hid my car keys in the garden, and I only found them
#    after bribing him with the breakfast I was supposed to eat."
#    (119 chars; the bribery twist is charming, but a dog and
#    car keys sits one step from the dog-ate-my-homework family
#    and from the transport cliches, and at 119 characters it is
#    right against the limit.)
# Winner: #4. It is the only candidate with no weak spot against
# the judge's five criteria: it really is an excuse for being late
# (trapped in the bathroom, not a story about the morning); it
# lands a real laugh through a surprising turn — the lock meant to
# keep intruders out decided its owner was one — with the punch
# arriving on the last words; it sounds exactly like something a
# person would say standing in the office doorway, one clean
# sentence with a snap; at 96 characters it is the tightest of
# the five; and a smart lock turning on its owner is nowhere near
# traffic, alarm clocks or flat tires.
LINE = "I got locked in my own bathroom because the smart lock decided I was an intruder in my own home."

MAX_CHARS = 120

OUTPUT_DIR = "/output"
FALLBACK_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def choose_output_path() -> str:
    """Prefer the sandbox /output; fall back to ./output locally."""
    try:
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        return os.path.join(OUTPUT_DIR, "entry.txt")
    except OSError:
        os.makedirs(FALLBACK_DIR, exist_ok=True)
        return os.path.join(FALLBACK_DIR, "entry.txt")


def write_entry(path: str) -> str:
    """Write LINE to path; fall back to ./output if /output is not writable.

    choose_output_path only proves the directory can be created, not
    that the file can be written (e.g. a read-only /output mount), so
    a failed write retries once in the local fallback directory
    instead of crashing. Returns the path actually written.
    """
    try:
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(LINE)
    except OSError:
        if os.path.dirname(path) == OUTPUT_DIR:
            os.makedirs(FALLBACK_DIR, exist_ok=True)
            path = os.path.join(FALLBACK_DIR, "entry.txt")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write(LINE)
        else:
            raise
    # chmod is cosmetic — the file is already written and readable.
    # A sandbox uid that cannot change modes (or a read-only mount)
    # must not turn a successful write into a failed run, so a
    # chmod failure only warns instead of crashing the entry.
    try:
        os.chmod(path, 0o644)
    except OSError:
        print(f"warning: could not chmod {path}", file=sys.stderr)
    return path


def main() -> int:
    try:
        path = write_entry(choose_output_path())
    except OSError:
        fallback = os.path.join(FALLBACK_DIR, "entry.txt")
        print(
            f"error: cannot write entry to {OUTPUT_DIR} or {fallback}",
            file=sys.stderr,
        )
        return 1

    # Read-back verification: the graded file must hold exactly the
    # rehearsed excuse, 1-120 characters, a single line, and not only
    # whitespace — the same checks the sealed gate applies. The
    # judge's brief also requires the entry to be a single sentence,
    # so verify it ends with a full stop and contains no other
    # sentence-ending punctuation (a second full stop, "!" or "?")
    # anywhere in the entry.
    # The write just succeeded, but the read-back can still fail
    # (e.g. the file lost read permission between write and verify),
    # so report that as a clean failure instead of an uncaught
    # traceback crashing the run.
    try:
        with open(path, "r", encoding="utf-8", newline="") as handle:
            written = handle.read()
    except OSError as exc:
        print(f"error: cannot read back {path}: {exc}", file=sys.stderr)
        return 1
    if written != LINE:
        print(f"error: entry.txt content mismatch: {written!r}", file=sys.stderr)
        return 1
    if not written.strip():
        print("error: entry is only whitespace", file=sys.stderr)
        return 1
    if "\n" in written or "\r" in written:
        print("error: entry must be a single line", file=sys.stderr)
        return 1
    if not 1 <= len(written) <= MAX_CHARS:
        print(
            f"error: entry length {len(written)} outside 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    if not written.endswith("."):
        print("error: entry is not a single complete sentence", file=sys.stderr)
        return 1
    if written.count(".") != 1:
        print("error: entry must be exactly one sentence", file=sys.stderr)
        return 1
    # A second sentence could also end in "!" or "?" without adding a
    # full stop, so the count above would miss it — reject those
    # terminators anywhere in the entry. The brief asks for one plain
    # declarative sentence, not a question or exclamation dressed as
    # one, and the winning line contains neither.
    if "!" in written or "?" in written:
        print("error: entry must be exactly one sentence", file=sys.stderr)
        return 1
    print(f"wrote {len(written)} characters to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
