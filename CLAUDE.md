# Care Feedback Analyser

A small Python machine learning project for a public GitHub portfolio. It reads a care comment and predicts its sentiment (positive, neutral or negative) and any of six themes.

## Working with me

- I am learning machine learning. Explain what you did in plain English, with a short example when it helps.
- Do one step at a time, and only what I asked for. Do not start the next step.
- Keep code short and simple. Prefer scikit-learn and pandas over custom code.
- If something is unclear, or you find a bug in another file, tell me before you change it.
- Do not commit or push unless I ask.

## Rules that must not be broken

1. **Real comments are private.** Never print, quote or copy text from `data/`. Show only counts, scores and column names. Use invented comments in tests, the README, reports and the demo.
2. **Never commit `data/` or `models/`.** Both must stay in `.gitignore`.
3. **Do not use the test set to choose or tune a model.** The final test for version 1 has been run. Do not run `train.py --final` again unless I ask. Compare ideas with cross-validation only.
4. **Keep people separate.** Split by `respondent`, so nobody is in both training and test data. Remove repeated comments before splitting. Do not change the `care-v1` text in `split.py`, because that would change the split.
5. **Report results honestly.** Do not change settings just to reach an expected score. A sudden jump in F1 probably means a data leak.
6. **No licence for this project's code.** Do not add a `LICENSE` file or call the project open source. The README credits the data source, pxtextmining (MIT, Copyright (c) 2021 NHS England). Keep that credit.
7. **Do not suggest that the NHS endorses this project.** Do not use NHS logos.

## Commands

Run these from the repo folder with `.venv` active (Windows: `.venv\Scripts\activate`).

```sh
pip install -e ".[dev]"              # install
python -m care_feedback.download     # fetch the CSV and check it
python -m care_feedback.clean        # write data/processed/comments.csv
python -m care_feedback.train        # cross-validate, then save models and scores
python -m care_feedback.evaluate     # show mistakes and cross-trust scores
streamlit run streamlit_app.py       # open the demo
ruff check .                         # lint
python -m pytest                     # test
```

## Files

Some of these may not exist yet, because the project is built step by step.

| File | Step | Purpose |
|---|---|---|
| `src/care_feedback/download.py` | 2 | Downloads one fixed version of the CSV and checks its SHA-256 |
| `src/care_feedback/clean.py` | 3 | Cleans the data. Defines `THEMES`, `clean()` and `load_clean()` |
| `src/care_feedback/split.py` | 4 | `split(df)` returns `(train, test)` |
| `src/care_feedback/train.py` | 5 | `make_model(task)`, `score(...)` and training |
| `src/care_feedback/evaluate.py` | 6 | Finds mistakes and tests across trusts |
| `src/care_feedback/predict.py` | 7 | Loads the models and predicts one comment |
| `streamlit_app.py` | 7 | The demo page |
| `reports/metrics.json` | 5 | Saved scores (committed) |

Step 8 is the final test and release. Step 9 compares DistilBERT.

## Data facts

- The cleaned file has 5,412 unique comments: 4,352 for training and 1,060 for the test.
- Sentiment labels: 3,206 positive, 1,547 negative and 624 neutral. Some comments have no sentiment label.
- Source scores of 1 and 2 are positive, 3 is neutral, and 4 and 5 are negative.
- The six themes are Staff, Access and waiting, Communication, Environment and food, Location and transport, and Activities. A comment can have several, or none.
- The two NHS trusts are shown as `NEAS` and `NHFT`. Activities appears only in `NHFT`.
- Always read the cleaned file with `load_clean()`. Plain `pd.read_csv` turns the comment "N/A" into a missing value.

## Expected scores

These are cross-validation F1 scores. A difference of about 0.02 is normal.

- **Sentiment:** average 0.68 (positive 0.88, negative 0.77, neutral 0.40)
- **Themes:** average 0.70
- **Tested on the other trust:** sentiment about 0.60, themes 0.38 to 0.41
- **Final test, version 1:** sentiment 0.67, themes 0.72

## Tests and CI

- Tests must run without the real CSV, because CI does not have it.
- CI runs `ruff check .` and `python -m pytest` on Python 3.13.
- Do not add a dependency without asking. If I agree, add it to `pyproject.toml`.