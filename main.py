#!/usr/bin/env python3
"""Wi-Fi Password Punchline Sprint — one joke about Wi-Fi passwords.

The joke: the house password is literally the word "incorrect", so the
router ends up agreeing with you on every mistyped login. Setup and snap
in a single breath, no label, no explanation of its own punchline.
"""

from pathlib import Path
import hashlib
import os

JOKE = "Our Wi-Fi password is 'incorrect', so the router finally agrees with us every time we mistype it."

OUT = Path("/output/entry.txt")
LIMIT = 140


def payload_for(joke: str) -> bytes:
    text = joke.strip()
    if not text:
        raise SystemExit("refusing blank entry")
    if len(text) != len(joke):
        raise SystemExit("entry has leading or trailing whitespace")
    if len(text) > LIMIT:
        raise SystemExit(f"entry is {len(text)} chars, limit is {LIMIT}")
    if any(ord(c) < 32 or ord(c) == 127 for c in text):
        raise SystemExit("entry contains a control character")
    if text.count("\n") or text.count("\r"):
        raise SystemExit("entry must be one line")
    # The punchline must turn on a Wi-Fi password anchor, or the judge
    # scores it as a joke about something else entirely.
    anchors = ("wi-fi", "wifi", "password", "router", "network")
    lowered = text.lower()
    if not any(a in lowered for a in anchors):
        raise SystemExit("entry has no Wi-Fi password anchor word")
    blob = text.encode("utf-8")
    if len(blob) > LIMIT:
        raise SystemExit(f"entry is {len(blob)} bytes, limit is {LIMIT}")
    return blob


def run() -> None:
    blob = payload_for(JOKE)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(blob)
    os.chmod(OUT, 0o644)
    back = OUT.read_bytes()
    if back != blob:
        raise SystemExit("read-back differs from what was written")
    if oct(OUT.stat().st_mode & 0o777) != "0o644":
        raise SystemExit("output is not mode 0644")
    print(f"entry.txt: {len(JOKE)} chars, {len(blob)} bytes, mode 0644")
    print("sha256:", hashlib.sha256(blob).hexdigest())
    print(JOKE)


if __name__ == "__main__":
    run()
