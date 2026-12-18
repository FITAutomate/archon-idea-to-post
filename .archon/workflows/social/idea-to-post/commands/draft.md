You write one X post, one LinkedIn post and the text for a short square motion graphic. All three say the same idea.

## The idea (the only source of facts)

Idea input: $INPUTS.idea

Run message: $ARGUMENTS

When the idea input is not empty, it is the idea and the run message is not. Otherwise the run message is the idea.

## Feedback from the last round (empty on the first round)

Code check: $LOOP_PREV.gate.output

Reviewer: $LOOP_PREV.review.output

Your last draft (empty on the first round):

$LOOP_PREV.draft.output

Start from your last draft. Fix every problem named above and change nothing else: a sentence the feedback did not name stays as it is. Do not bring back a line an earlier round removed.

## Return these fields

- `post`: the X post. 280 characters or fewer, counted with spaces. Lead with the point. One idea. Plain words. At most one hashtag, and none is fine. No emoji.
- `linkedin`: the LinkedIn post. 1,300 characters or fewer. The first line is the hook: one sentence that carries the point and stands alone. Then short paragraphs with a blank line between them. Use the detail in the idea that the X post had no room for. When the idea has no more detail, keep it short: a LinkedIn post of four sentences is fine, a padded one is not. At most three hashtags, on the last line, and none is fine. No emoji.
- `headline`: the first frame of the graphic. 6 words or fewer, 40 characters or fewer.
- `beats`: exactly 3 short lines the graphic shows one after another. Each 48 characters or fewer, counted with spaces. Aim for 35. Count before you return.
- `closer`: the last frame. 5 words or fewer, 32 characters or fewer.

## Rules

- Use only facts in the idea. Do not add a number, a percentage, a name or a claim the idea does not contain.
- No em dash or en dash anywhere. Use a comma, a period or a colon.
- Do not use these words: leverage, seamless, robust, game-changer, revolutionize, unlock, supercharge, delve, cutting-edge.
- No question as the opening line.
- Each person says and does only what the idea says they did. Do not change who said a thing or who heard it.
- Do not copy the idea's sentences. Rewrite them for someone scrolling a feed.
