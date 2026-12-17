#!/usr/bin/env python3
"""Your Pillow Texts You at Midnight -- entry writer.

Gate (sealed scorer): /output/entry.txt must be UTF-8
text of 1 to 140 characters, not only white space. The
judge brief adds that the line ends with a period. This
program refuses to write anything outside either rule.

Judge brief, most important first:
  1. A funny text a pillow might send you at midnight,
     ending with a period; anything off that subject
     loses to anything on it.
  2. Funny decides first: a real laugh or sharp twist
     sits well above a line that only raises a smile.
  3. The pillow stays in character -- its complaint,
     nagging or tenderness sounds like it comes from
     the thing you sleep on.
  4. The twist arrives quickly and the last beat lands
     cleanly, the closing period giving it snap.
  5. The idea feels fresh rather than a stock pillow
     complaint.

Three candidates adjudicated against that list:

Candidate A (rejected): "Please stop drooling apologies
into me and just text her back." It knows too much, which
is funny (2), and only a pillow receives drooled
apologies (3). But it never says midnight (1) and the
twist points away from the pillow toward a romance the
reader must invent, so the last beat wobbles (4).

Candidate B (rejected): "You tell me everything at
2 a.m., then act surprised I know where the tears go."
Tender, true, and unmistakably the pillow's voice (3),
with a clean closing beat (4). It loses on criterion
2: it earns a wince of recognition, not a laugh, and
the brief puts funny first. The hour is also 2 a.m.,
not the midnight the subject names (1).

Candidate C (shipped): at midnight, after nine flips,
the pillow reports that its cool side has filed for
divorce. Criterion 1: it opens "It's midnight" and it
is a text only a pillow could send. Criterion 2: the
divorce filing is a sharp, visual twist -- the cool
side is the half everyone keeps chasing. Criterion 3:
flipping is the pillow's whole working life, so the
complaint is spoken from inside the job. Criterion 4:
midnight, nine flips, divorce -- three beats, the last
one final, sealed by the period. Criterion 5: the cool
side as a spouse leaving is a fresh angle, not the
stock "you drool on me" complaint.

What this program does: validates the line against the
gate before writing, writes it atomically (temp sibling
plus os.replace) with scorer-readable permissions, then
reads the landed bytes back, proves byte identity, and
validates the read-back text again.
"""

import os
from pathlib import Path

# --- Gate constants -------------------------------------------------------

MIN_CHARS = 1
MAX_CHARS = 140
ENCODING = "utf-8"
NEWLINE = "\n"
FINAL_PERIOD = "."
FILE_MODE = 0o644
DIR_MODE = 0o755
TMP_SUFFIX = ".tmp"
ENTRY_NAME = "entry.txt"
SYSTEM_OUTPUT = Path("/output") / ENTRY_NAME
LOCAL_OUTPUT = Path("output") / ENTRY_NAME
OUTPUT_PATH = SYSTEM_OUTPUT if SYSTEM_OUTPUT.parent.is_dir() else LOCAL_OUTPUT

# Revision after the first draft: the doubled "and ...
# and" became a comma chain, so the three beats --
# midnight, nine flips, divorce -- arrive without a
# stumble and the last one lands clean (criterion 4).
ENTRY_TEXT = (
    "It's midnight, you've flipped me nine times, and the "
    "cool side just filed for divorce."
)


# --- Validation -----------------------------------------------------------


def validate(text: str, stage: str) -> None:
    """Prove `text` satisfies the sealed gate.

    Called on the entry before writing and again on the
    read-back text afterwards, so a corruption introduced
    by the filesystem is caught the same way a bad draft
    would be. The gate counts characters, so the check
    counts characters of the decoded text, and the byte
    length is checked separately through a strict UTF-8
    round trip. The judge brief's closing period is
    checked here too, since a line without it is
    off-brief before it is judged.
    """
    assert isinstance(text, str), f"{stage}: entry is not text"
    assert text.strip(), f"{stage}: entry is only white space"
    assert "\n" not in text and "\r" not in text, (
        f"{stage}: entry must be a single line"
    )
    assert MIN_CHARS <= len(text) <= MAX_CHARS, (
        f"{stage}: {len(text)} characters, gate is "
        f"{MIN_CHARS}-{MAX_CHARS}"
    )
    assert text == text.strip(), (
        f"{stage}: leading or trailing white space wastes the gate"
    )
    assert "  " not in text, f"{stage}: double space sags the line"
    assert text.endswith(FINAL_PERIOD), (
        f"{stage}: the line must finish with a period"
    )
    encoded = text.encode(ENCODING)
    assert encoded.decode(ENCODING) == text, (
        f"{stage}: UTF-8 round trip changed the text"
    )


# --- Output ---------------------------------------------------------------


def _chmod_quietly(path: Path, mode: int) -> None:
    """Best-effort permission fix; some filesystems refuse."""
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_atomically(destination: Path, payload: bytes) -> None:
    """Write via a temp sibling + rename so no partial file lands."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    _chmod_quietly(destination.parent, DIR_MODE)
    temp_path = destination.with_name(destination.name + TMP_SUFFIX)
    temp_path.write_bytes(payload)
    _chmod_quietly(temp_path, FILE_MODE)
    os.replace(temp_path, destination)
    _chmod_quietly(destination, FILE_MODE)


def main() -> None:
    validate(ENTRY_TEXT, "entry before writing")
    payload = (ENTRY_TEXT + NEWLINE).encode(ENCODING)

    write_atomically(OUTPUT_PATH, payload)

    landed = OUTPUT_PATH.read_bytes()
    assert landed == payload, "written output differs from the entry"
    landed_text = landed.decode(ENCODING)
    assert landed_text.endswith(NEWLINE), "output lost its final newline"
    validate(landed_text.rstrip(NEWLINE), "output read back")
    print(
        f"wrote {OUTPUT_PATH} ({len(landed)} bytes, "
        f"{len(ENTRY_TEXT)} characters)"
    )


if __name__ == "__main__":
    main()
