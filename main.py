#!/usr/bin/env python3
"""Entry program for the make.fun competition "news-image-20261125".

Task: "Sum up 25 November's world news in one image."

The image itself lives beside this file as entry.png: a broadsheet front
page that sums up the world news of Wednesday 25 November 2026 in one
image - Asia's tech stocks plunge on AI doubts (Kospi -6.2%, Samsung
-9.9%, SK Hynix -11.1%, Nikkei -2.8%) while the Dow closes above 50,000
for the first time; the Gulf crisis widens in Hormuz and at Ras Tanura;
Pakistan's first astronaut reaches Tiangong; and the Sudan, Indonesia
and Pacific stories run below. It was drawn by build_art.py in this
repository from headlines verified against at least two sources each.

This program's whole job is to deliver those exact bytes to the grader:
it reads entry.png from its own directory inside the repository and
writes it to <output>/entry.png, where <output> is the directory named
by MAKEFUN_OUTPUT_DIR, or /output when that is not set. Standard
library only, no network, and the same bytes on every run.
"""

import hashlib
import os
import sys
from pathlib import Path

OUTPUT_NAME = "entry.png"
SOURCE_NAME = "entry.png"
# The gate's limits for this competition, and the digest of the shipped
# image: the copy is only a success while both hold, so a truncated or
# swapped file fails loudly here instead of silently at the grader.
MAX_BYTES = 1_048_576
EXPECTED_SHA256 = "455faf8b839ea905ca254edfe9c4c7484c757ac803463855a6bed264d3a84e62"
CHUNK = 65_536


def deliver() -> Path:
    """Stream entry.png into the output directory, verifying as we go."""
    source = Path(__file__).resolve().parent / SOURCE_NAME
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / OUTPUT_NAME
    digest = hashlib.sha256()
    written = 0
    with source.open("rb") as src, target.open("wb") as dst:
        while block := src.read(CHUNK):
            digest.update(block)
            dst.write(block)
            written += len(block)
    if written > MAX_BYTES:
        raise SystemExit(f"entry.png is {written} bytes, over the 1 MiB gate limit")
    if digest.hexdigest() != EXPECTED_SHA256:
        raise SystemExit("entry.png digest mismatch: the shipped image changed")
    return target


def main() -> int:
    target = deliver()
    print(f"news-image-20261125: wrote {target} ({target.stat().st_size} bytes, "
          f"sha256 verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
