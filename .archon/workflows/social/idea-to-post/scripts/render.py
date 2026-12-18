"""Render step for idea-to-post. No model here.

Fills template/index.html with the checked draft and the look in look.json,
writes post.txt, post-linkedin.txt and post.json, then runs `hyperframes render` to clip.mp4.
All output goes to ARTIFACTS_DIR.
"""
import html
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

WORKFLOW = Path(".archon/workflows/social/idea-to-post")  # cwd is the repo root in a run
HYPERFRAMES = "hyperframes@0.10.46"


def main() -> int:
    out = Path(os.environ["ARTIFACTS_DIR"])
    draft = json.loads((out / "draft.json").read_text(encoding="utf-8"))  # saved by the gate
    look = json.loads((WORKFLOW / "look.json").read_text(encoding="utf-8"))

    (out / "post.txt").write_text(draft["post"] + "\n", encoding="utf-8")
    (out / "post-linkedin.txt").write_text(draft["linkedin"] + "\n", encoding="utf-8")
    (out / "post.json").write_text(json.dumps(draft, indent=2), encoding="utf-8")

    page = (WORKFLOW / "template" / "index.html").read_text(encoding="utf-8")
    slots = {"HEADLINE": draft["headline"], "BEAT1": draft["beats"][0], "BEAT2": draft["beats"][1],
             "BEAT3": draft["beats"][2], "CLOSER": draft["closer"]}
    for key, value in slots.items():
        page = page.replace("{{" + key + "}}", html.escape(value))
    for key, value in look.items():
        page = page.replace("{{look." + key + "}}", value)
    if "{{" in page:
        print("template has an unfilled slot", file=sys.stderr)
        return 1

    project = out / "project"
    project.mkdir(exist_ok=True)
    (project / "index.html").write_text(page, encoding="utf-8")
    shutil.copy(WORKFLOW / "template" / "hyperframes.json", project / "hyperframes.json")

    npx = shutil.which("npx") or shutil.which("npx.cmd")
    if not npx:
        print("npx not found: install Node.js", file=sys.stderr)
        return 1
    run = subprocess.run([npx, "-y", HYPERFRAMES, "render", str(project), "-o", str(out / "clip.mp4"), "--quiet"],
                         capture_output=True, text=True, timeout=840)
    if run.returncode != 0:
        print((run.stderr or run.stdout)[-1500:], file=sys.stderr)
        return run.returncode
    print(json.dumps({"clip": str(out / "clip.mp4"), "post": str(out / "post.txt"),
                      "linkedin": str(out / "post-linkedin.txt")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
