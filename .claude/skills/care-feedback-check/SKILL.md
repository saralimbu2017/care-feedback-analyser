---
name: care-feedback-check
description: "Use in the Care Feedback Analyser repo before a commit, or when asked to check a change: runs lint, tests, data leak, privacy and score checks."
---

# Check a change before it is committed

Run these checks in order from the repo folder, with `.venv` active. Never print, quote or copy a real patient comment. Report problems before you fix them. Do not commit or push.

## 1. Code

```sh
ruff check .
python -m pytest
```

## 2. Files that must stay out of Git

```sh
git status --short
git ls-files data models
```

The second command must print nothing. If it lists a file, stop and tell the user. If that file was already pushed, say that removing it now does not remove it from the Git history.

## 3. Data leaks and privacy

Skip this step if `data/processed/comments.csv` or `split.py` does not exist yet, and say so.

Save this as `data/check_privacy.py`, which Git ignores. Run `python data/check_privacy.py`, then delete it. It prints only counts and file names.

```python
import subprocess
from pathlib import Path

from care_feedback.clean import load_clean
from care_feedback.split import split

df = load_clean()
train, test = split(df)
print("People in both groups:", len(set(train["respondent"]) & set(test["respondent"])))
print("Comments in both groups:", len(set(train["text"]) & set(test["text"])))


def tidy(text):
    return " ".join(text.lower().split())


comments = {tidy(t) for t in df["text"] if len(t.split()) >= 6}
command = ["git", "ls-files", "--cached", "--others", "--exclude-standard"]
for name in subprocess.run(command, capture_output=True, text=True).stdout.splitlines():
    if not Path(name).is_file():
        continue
    content = tidy(Path(name).read_text(encoding="utf-8", errors="ignore"))
    found = sum(comment in content for comment in comments)
    if found:
        print(f"{name}: contains {found} real comment(s)")
print("Privacy scan finished")
```

Both counts must be 0, and no file may be listed. The scan finds only whole comments of six words or more, so also check new examples in the README, reports, tests and demo. They must be invented. Images are not scanned: ask the user to check any screenshot.

## 4. Scores

Do this only if `clean.py`, `split.py` or `train.py` changed.

```sh
python -m care_feedback.train
git diff reports/metrics.json
```

- Never add `--final`. Before step 8, `metrics.json` must not contain a `test` score.
- Compare the averages with the last commit. A change of up to about 0.02 can be chance.
- If a score rises sharply, look for a data leak before you call it an improvement.
- If a score falls, say so plainly. Do not change settings to hide it.

## 5. Report

Finish with a short table, then one line that says whether it is ready to commit.

| Check | Result |
|---|---|
| Lint and tests | Pass or fail |
| Private files kept out of Git | Pass or fail |
| Leaks and privacy | Pass, fail or skipped |
| Scores | Old and new averages, or not needed |

If anything failed, explain the problem in plain English and suggest one fix.