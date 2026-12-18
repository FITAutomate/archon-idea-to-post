"""Code gate for idea-to-post: every check here is a fact, so no model decides it.

Reads the draft (INPUTS_DRAFT, JSON) and the idea (ARGUMENTS). Inside the loop it saves the
draft to ARTIFACTS_DIR/draft.json. With an empty INPUTS_DRAFT (the final gate) it reads that file.
Prints {"ok": bool, "problems": [str]} so the loop can feed problems back to the draft node.
With INPUTS_STRICT=1 it also exits 1 on any problem: the final gate after the loop.
"""
import json
import os
import re
import sys

LIMITS = {"post": 280, "linkedin": 1300, "headline": 40, "closer": 32}
HASHTAGS = {"post": 1, "linkedin": 3}  # the most hashtags each post may carry
BEAT_LIMIT = 48
BANNED = ["leverage", "seamless", "robust", "game-changer", "revolutionize",
          "unlock", "supercharge", "delve", "cutting-edge"]


def numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+(?:[.,]\d+)?", text))


def check(draft: dict, idea: str) -> list[str]:
    problems = []
    for field in LIMITS:
        value = draft.get(field)
        if not isinstance(value, str) or not value.strip():
            problems.append(f"{field} is empty")
        elif len(value) > LIMITS[field]:
            problems.append(f"{field} is {len(value)} characters, limit {LIMITS[field]}")
    beats = draft.get("beats")
    if not isinstance(beats, list) or len(beats) != 3:
        problems.append("beats must be exactly 3 lines")
        beats = beats if isinstance(beats, list) else []
    for i, beat in enumerate(beats, 1):
        if not isinstance(beat, str) or not beat.strip():
            problems.append(f"beat {i} is empty")
        elif len(beat) > BEAT_LIMIT:
            problems.append(f"beat {i} is {len(beat)} characters, limit {BEAT_LIMIT}")

    text = " ".join(str(draft.get(f, "")) for f in LIMITS) + " " + " ".join(map(str, beats))
    if "—" in text or "–" in text:
        problems.append("contains an em dash or en dash")
    for field, most in HASHTAGS.items():
        if str(draft.get(field, "")).count("#") > most:
            problems.append(f"{field} has more than {most} hashtag{'s' if most > 1 else ''}")
    lower = text.lower()
    for word in BANNED:
        if word in lower:
            problems.append(f"banned word: {word}")
    def words(t: str) -> list[str]:
        return re.findall(r"[a-z0-9']+", t.lower())
    idea_text = " ".join(words(idea))
    for field in HASHTAGS:
        post_words = words(str(draft.get(field, "")))
        shared = sum(1 for i in range(len(post_words) - 7) if " ".join(post_words[i:i + 8]) in idea_text)
        windows = max(len(post_words) - 7, 1)
        if post_words and shared / windows > 0.4:  # a retold story may repeat a phrase; a pasted idea repeats most of it
            problems.append(f"{field} copies the idea word for word: rewrite it for a reader scrolling a feed")
    if str(draft.get("linkedin", "")).strip() == str(draft.get("post", "")).strip() != "":
        problems.append("linkedin is the X post again: write it for LinkedIn")
    invented = numbers(text) - numbers(idea)
    if invented:
        problems.append(f"numbers not in the idea: {', '.join(sorted(invented))}")
    return problems


def main() -> int:
    idea = os.environ.get("INPUTS_IDEA") or os.environ.get("ARGUMENTS", "")
    if not idea.strip():
        print(json.dumps({"ok": False, "problems": ["no idea given: pass two or three sentences"]}))
        return 1
    saved = os.path.join(os.environ.get("ARTIFACTS_DIR", "."), "draft.json")
    try:
        if os.environ.get("INPUTS_DRAFT", "").strip():
            draft = json.loads(os.environ["INPUTS_DRAFT"])
            with open(saved, "w", encoding="utf-8") as f:
                json.dump(draft, f, indent=2)
        else:
            with open(saved, encoding="utf-8") as f:
                draft = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(json.dumps({"ok": False, "problems": [f"draft is not JSON: {e}"]}))
        return 1
    problems = check(draft, idea)
    print(json.dumps({"ok": not problems, "problems": problems}))
    if problems and os.environ.get("INPUTS_STRICT") == "1":
        print("final gate refused the draft: " + "; ".join(problems), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
