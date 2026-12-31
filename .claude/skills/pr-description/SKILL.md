---
name: pr-description
description: "Use after pushing a branch, before opening a pull request, or when asked for a PR description: writes a title and description from the real changes."
---

# Write a pull request description

Describe only what the commits and the diff show. Do not guess.

## 1. Look at the changes

```sh
git fetch origin
git branch --show-current
git status --short
git log --oneline origin/main..HEAD
git diff --stat origin/main...HEAD
git diff origin/main...HEAD
```

- If the branch is `main`, or there are no new commits, say that there is nothing to open a pull request for, and stop.
- If there are uncommitted changes, say that they are not included.
- If anything from `data/` or `models/` is in the diff, stop and tell the user.

## 2. Write it

Give the title, then the description in one Markdown block that is ready to copy.

- **Title:** under 70 characters, starting with a verb, such as "Add respondent split and tests".
- **Description:** use this layout, and leave out any section that does not apply.

```markdown
## What changed
- One short bullet for each main change

## Why
One or two plain sentences.

## Results
Scores before and after, only if reports/metrics.json changed.

## How it was checked
- Only checks that were really run, with their results

## Notes
Known limits, or what comes next.
```

## Rules

- Use plain English and keep it under 200 words.
- Never quote a real patient comment.
- Never say that a check passed unless it was run in this session or the user confirmed it. Otherwise write "Not run".
- Say that scores are from cross-validation, not the final test.
- If a pull request is already open, describe the whole branch, not just the last push.
- Do not open or edit a pull request unless the user asks.