"""Read the queue file and pick the open ideas for this run. No model here.

The queue is Markdown. An idea is one bullet: `- [ ] two or three sentences`. Lines indented
under a bullet belong to it. `- [x]` is an idea a batch already turned into a post.
Prints {"queue": path, "ideas": [text], "lines": [line number of each idea's bullet]}.
`ideas` holds plain text only: an id or a date beside it would count as a number the idea
contains and weaken the invented-number check.
"""
import json
import os
import re
import sys
from pathlib import Path

OPEN = re.compile(r"^- \[ \] +(.*\S)\s*$")
BULLET = re.compile(r"^- ")


def open_ideas(text: str) -> list[tuple[int, str]]:
    found, current = [], None
    for number, line in enumerate(text.splitlines()):
        match = OPEN.match(line)
        if match:
            current = [number, match.group(1)]
            found.append(current)
        elif current and line[:1] in (" ", "\t") and line.strip():
            current[1] += " " + line.strip()
        elif BULLET.match(line) or not line.strip():
            current = None
    return [(number, idea) for number, idea in found]


def main() -> int:
    queue = Path(os.environ.get("INPUTS_QUEUE") or "ideas.md")
    try:
        limit = int(os.environ.get("INPUTS_LIMIT") or "5")
    except ValueError:
        print("limit must be a whole number", file=sys.stderr)
        return 1
    if limit < 1:
        print("limit must be 1 or more", file=sys.stderr)
        return 1
    if not queue.is_file():
        print(f"no queue file at {queue.resolve()}", file=sys.stderr)
        return 1
    picked = open_ideas(queue.read_text(encoding="utf-8"))[:limit]
    if not picked:
        print(f"no open idea in {queue}: add a line that starts with '- [ ] '", file=sys.stderr)
        return 1
    print(json.dumps({"queue": str(queue.resolve()), "ideas": [idea for _, idea in picked],
                      "lines": [number for number, _ in picked]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
