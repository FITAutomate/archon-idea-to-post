# idea-to-post

An Archon workflow that turns two or three sentences into an X post, a LinkedIn post and a 10-second square motion graphic that say the same thing. A second workflow, `post-batch`, runs it over a queue of ideas.

![The example clip](example/clip.gif)

![Three frames from the example clip](example/frames.png)

Built for the Dynamous Mini Hackathon #5, "Archon workflows for anything but coding", on 2026-12-18.

```bash
archon workflow run idea-to-post --no-worktree \
  "Most small businesses lose a day a week to copy-paste between their tools. A governed workflow does that work the same way every time, logs every step, and asks a person before it touches money or a customer."
```

You get `post.txt` (X), `post-linkedin.txt`, `post.json` and `clip.mp4` (1080x1080) in the run's artifacts folder. Posting stays your job. The workflow never touches X or LinkedIn.

## Why FIT Automate built this

FIT Automate builds governed automation for small businesses. AI does the judgment, code does the checking, and a person stays in control of anything public. This workflow is that model pointed at our own marketing. Ideas come out of client calls, events and podcast appearances, and most never become a post because writing it and making a graphic takes time we spend on clients. Now an idea is a sentence or three and one command. Swap `look.json` and the same workflow makes posts in a client's colors. The run log is the proof we show clients that AI inside a workflow can be checked, not just trusted.

## Why a workflow and not a skill

One prompt that says "write a post and make a graphic" can't promise much. It can add a statistic nobody gave it. It can write a headline too long for the frame. It can do both differently tomorrow.

This workflow splits the job so each part is done by the thing that is good at it:

| Step | Who does it | Why |
|---|---|---|
| Draft the post, headline, 3 beats and closer | A model, typed output | Wording is judgment |
| 280 characters, slot lengths, no em dash, no banned words, no number the idea didn't contain, no copying the idea word for word | A Python script | These are facts. A model should not "check" them |
| Same idea, point first, no hype, reads like a person | A second model with a fresh context, against `rubric.md` | Judgment, but independent of the writer |
| Build the graphic | A fixed HTML template, filled by a script | The model never writes HTML, so the layout can't break |
| Render the MP4 | HyperFrames | Deterministic render from HTML and GSAP |
| Prove the output exists | A bash check | Exit code, not vibes |

## How it runs

```mermaid
flowchart TD
  A[idea: 2 or 3 sentences] --> L
  subgraph L[write-loop: up to 4 rounds]
    D[draft<br/>AI, typed fields] --> G[gate<br/>script: facts and lengths]
    D --> R[review<br/>AI, fresh context, rubric.md]
  end
  L -->|gate.ok AND review.pass| F[final-gate<br/>same script, strict]
  F --> X[render<br/>template + HyperFrames]
  X --> P[proof<br/>clip.mp4 and both posts exist]
```

Each round, the draft node sees the gate's problem list and the reviewer's notes from the round before. The loop ends when both pass (`until_bash`). Four failed rounds fail the run, and nothing renders.

## A batch from a queue

`post-batch` takes the open ideas from a queue file and runs `idea-to-post` once for each. Copy `ideas.example.md` to `ideas.md` and add one bullet per idea:

```markdown
- [ ] Two or three sentences. Put in every fact the post may use.
```

```bash
archon workflow run post-batch --no-worktree --input queue=ideas.md --input limit=5 "batch"
```

```mermaid
flowchart LR
  Q[ideas.md<br/>open bullets] --> L[load<br/>script]
  L --> E[post-each<br/>one idea-to-post child run per idea]
  E --> C[collect<br/>script]
  C --> B[batch.md and one folder per idea]
  C -->|ticks the ideas that became a post| Q
```

Each idea is its own child run, with its own loop, gates and artifacts. An idea the gates refuse stays open in the queue and `batch.md` says so; the other ideas still finish. A batch where no idea produced a post fails. `batch.md` puts each idea beside its two posts, so you read the post against the idea before you post it.

The queue file is the whole interface. A person can fill it, or an agent that prepares ideas ahead of time.

## Archon features it uses

- `loop_group` with `until_bash` over two structured outputs: one from code, one from an AI reviewer
- `output_format` on both AI nodes, so the loop condition reads typed fields, not prose
- `context: fresh` on the reviewer, so it judges the draft without the writer's reasoning
- `$LOOP_PREV.<node>.output` to feed each round's refusals back into the next draft. In run 2, round 3 dropped the copied post after the gate named it. The run log does not store prompts, so that is a hint, not proof
- `script:` nodes with `runtime: uv` and `with:` bindings for every value a script reads
- A versioned rubric file as the reviewer's standard. Change the rubric, change what passes
- `workflow:` with `fan_out` in `post-batch`: one governed child run per idea, two at a time, and `returns:` on the child so the parent reads each run's file paths
- One workflow folder: YAML, commands, scripts, template, look, fixtures. Copy the folder to reuse it, at the same path: `render.py` and `review.md` name `.archon/workflows/social/idea-to-post/`

## Fixtures

```text
$ archon workflow test idea-to-post
✔ fixtures/invented-number.stubs.yaml
✔ fixtures/pass.stubs.yaml
2 passed, 0 failed
```

`invented-number` is the one that matters. It runs the gate script for real against a draft that adds "40%" and an em dash, with the reviewer stubbed to approve. The gate refuses every round, the loop fails, and nothing renders. A code check that has never been seen failing proves nothing.

## Real runs, including the one that failed

Same idea every time: "Most small businesses lose a day a week to copy-paste between their tools. A governed workflow does that work the same way every time, logs every step, and asks a person before it touches money or a customer."

**Run 1** passed, but the post was the idea pasted back word for word. Nothing caught it, so I added a code check for copying.

**Run 2** failed, and that is the workflow doing its job:

| Round | Code gate | Reviewer |
|---|---|---|
| 1 | ok | refused, rubric line 2: the post opened on the fragment "A day a week." |
| 2 | refused: post copies the idea word for word | |
| 3 | refused: beat 2 is 50 characters, beat 3 is 52, limit 48 | |

Out of rounds, nothing rendered. I allowed a fourth round and told the writer to count characters.

**Run 3** passed both gates on round one and rendered in about 2.5 minutes. The post, the fields and the clip are in [`example/`](example/):

> Copy-paste between tools eats a day a week at most small businesses. A governed workflow takes it over: same result every run, every step logged, and a person approves before money or a customer is touched. #automation

**Run 4** used a real idea: a story from my guest spot on episode 32 of the It's Adam podcast. It failed after 4 rounds. The copy check flagged every retold phrase as copying, and the reviewer twice refused a beat that stated "3 to 5 hours" as a fact when the idea said "if". The reviewer was right. The copy check was too strict, so it now flags a post only when more than 40% of it repeats the idea.

**Run 5** is the same idea after that fix, and it passed. [`example/podcast/`](example/podcast/) holds a later run of the same story, with the LinkedIn post beside the X post.

## Change the look

`look.json` holds five values: background, text, accent, muted, font. Swap them for your brand. The template reads them; nothing else changes.

## Requirements

- Archon CLI (tested on v0.19.0)
- Python with `uv`
- Node.js (`npx` fetches HyperFrames 0.10.46 on first run; a render took about 2.5 minutes on a Windows 11 workstation)
- ffmpeg on PATH (present on the test machine; not checked without it)

## Layout

```text
.archon/workflows/social/idea-to-post/
  idea-to-post.yaml       the workflow
  commands/draft.md       writer prompt
  commands/review.md      reviewer prompt
  rubric.md               what the reviewer checks
  scripts/facts_gate.py   the code gate
  scripts/render.py       fills the template, runs HyperFrames
  template/index.html     the square motion graphic, with slots
  look.json               colors and font
  fixtures/               one green path, one real-code red path
.archon/workflows/social/post-batch/
  post-batch.yaml         the batch workflow
  scripts/load_queue.py   picks the open ideas
  scripts/collect_batch.py  one folder per idea, batch.md, ticks the queue
  fixtures/               one green path, one real-code red path
ideas.example.md          a queue to copy to ideas.md
```

MIT licensed. By [FIT Automate](https://fitautomate.com).
