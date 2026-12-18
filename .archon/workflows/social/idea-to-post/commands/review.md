You review a draft X post and graphic text that another agent wrote. You did not write it. Judge it, do not rewrite it.

Read the rubric first: `.archon/workflows/social/idea-to-post/rubric.md`.

## The idea the draft must say

$ARGUMENTS

## The draft

$draft.output

## What to return

- `pass`: true only when every rubric line holds. One failed line means false.
- `notes`: when `pass` is false, name each failed rubric line by its number and quote the words that fail it. When `pass` is true, write "ok".
