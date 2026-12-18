"""Collect the batch: one folder per idea, one review page, and the queue ticked. No model here.

Reads INPUTS_PICKED (the load node's output) and INPUTS_RESULTS (one entry per idea, in
order: the child run's {clip, post, linkedin} paths, or a failure marker).
Writes ARTIFACTS_DIR/NN-slug/ with the three files and post.json, and ARTIFACTS_DIR/batch.md.
Ticks an idea in the queue file only when its child run produced all three files.
Exits 1 when no idea produced a post, so an empty batch is not reported as a success.
"""
import json
import os
import re
import shutil
import sys
from pathlib import Path

FILES = {"post": "post.txt", "linkedin": "post-linkedin.txt", "clip": "clip.mp4"}


def as_result(entry) -> dict | None:
    """A child's paths, or None when the child failed or returned something else."""
    if isinstance(entry, str):
        try:
            entry = json.loads(entry)
        except json.JSONDecodeError:
            return None
    if not isinstance(entry, dict) or entry.get("archon_failed"):
        return None
    if not all(isinstance(entry.get(key), str) and Path(entry[key]).is_file() for key in FILES):
        return None
    return entry


def slug(idea: str) -> str:
    return "-".join(re.findall(r"[a-z0-9]+", idea.lower())[:5]) or "idea"


def main() -> int:
    out = Path(os.environ["ARTIFACTS_DIR"])
    picked = json.loads(os.environ["INPUTS_PICKED"])
    try:
        results = json.loads(os.environ.get("INPUTS_RESULTS") or "[]")
    except json.JSONDecodeError:
        results = []
    if not isinstance(results, list):
        results = []
    ideas, lines = picked["ideas"], picked["lines"]

    page = ["# Batch", "", "Read each post against its idea before you post it. Nothing here was posted.", ""]
    done_lines = []
    for index, idea in enumerate(ideas):
        result = as_result(results[index]) if index < len(results) else None
        page += [f"## {index + 1}. {idea}", ""]
        if result is None:
            page += ["**Refused.** The gates did not pass this idea, or the render failed. It stays open in the queue.", ""]
            continue
        folder = out / f"{index + 1:02d}-{slug(idea)}"
        folder.mkdir(exist_ok=True)
        for key, name in FILES.items():
            shutil.copy(result[key], folder / name)
        fields = Path(result["post"]).with_name("post.json")  # the render step writes it beside post.txt
        shutil.copy(fields, folder / "post.json")
        clip = json.loads(fields.read_text(encoding="utf-8"))
        done_lines.append(lines[index])
        x_post = (folder / "post.txt").read_text(encoding="utf-8").strip()
        linkedin = (folder / "post-linkedin.txt").read_text(encoding="utf-8").strip()
        page += [f"Folder: `{folder.name}/` (clip.mp4, post.txt, post-linkedin.txt)", "",
                 f"**X** ({len(x_post)} characters)", "", "> " + x_post.replace("\n", "\n> "), "",
                 f"**LinkedIn** ({len(linkedin)} characters)", "", "> " + linkedin.replace("\n", "\n> "), "",
                 "**Clip text**", "", *[f"- {line}" for line in (clip["headline"], *clip["beats"], clip["closer"])], ""]
    (out / "batch.md").write_text("\n".join(page), encoding="utf-8")

    # Tick by line number, and only a line that is still the open bullet the load node read:
    # a queue edited while the batch ran must not get the wrong idea ticked.
    queue = Path(picked["queue"])
    text = queue.read_text(encoding="utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    rows = text.splitlines()
    for number in done_lines:
        idea = ideas[lines.index(number)]
        if number < len(rows) and rows[number].startswith("- [ ] ") and idea.startswith(rows[number][6:].strip()):
            rows[number] = "- [x] " + rows[number][6:]
        else:
            print(f"queue changed during the run; tick this idea yourself: {idea[:60]}", file=sys.stderr)
    queue.write_text(newline.join(rows) + newline, encoding="utf-8", newline="")

    print(json.dumps({"ready": len(done_lines), "refused": len(ideas) - len(done_lines),
                      "report": str(out / "batch.md")}))
    if not done_lines:
        print("no idea in the batch produced a post", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
