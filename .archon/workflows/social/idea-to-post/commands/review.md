You review a draft X post, LinkedIn post and graphic text that another agent wrote. You did not write it. Judge it, do not rewrite it.

Read the rubric first: `.archon/workflows/social/idea-to-post/rubric.md`.

## The idea the draft must say

Idea input: $INPUTS.idea

Run message: $ARGUMENTS

When the idea input is not empty, it is the idea and the run message is not. Otherwise the run message is the idea.

## The draft

$draft.output

## What to return

- `pass`: true only when every rubric line holds. One failed line means false.
- `notes`: when `pass` is false, name each failed rubric line by its number and quote the words that fail it. When `pass` is true, write "ok".
