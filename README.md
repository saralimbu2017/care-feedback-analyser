# Care Feedback Analyser

Reads a patient's comment and predicts its **sentiment** (positive, neutral or negative) and the **themes** it mentions, such as staff or waiting times.

> **Status:** version 1. The pipeline, models, error analysis and local demo are finished. A public demo and a DistilBERT comparison may follow.

![Care Feedback Analyser](reports/demo.png)

## Why

Care services often receive more written feedback than staff can read. Sorting comments automatically shows what people praise and what needs fixing. This is a learning project that uses real, labelled NHS feedback.

## Quick start

You need Python 3.11 or newer. Run these from the repo folder:

```sh
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python -m care_feedback.download     # fetch the data and check it
python -m care_feedback.clean        # one tidy row per unique comment
python -m care_feedback.train        # train, and save scores to reports/
streamlit run streamlit_app.py       # open the demo
```

Run the tests with `python -m pytest`. Run `python -m care_feedback.evaluate` to see the mistakes and the cross-trust scores.

## Data

This project uses `v6framework_230831.csv` from [pxtextmining](https://github.com/The-Strategy-Unit/pxtextmining): 7,908 rows of feedback collected through the [NHS Friends and Family Test](https://www.england.nhs.uk/fft/) and labelled by people for sentiment and theme. It covers two NHS trusts.

The data is **not stored in this repository**. The download script fetches one fixed version from the source and checks that it has not changed.

| Column | Used for |
|---|---|
| `FFT answer` | The comment, which is the model's input |
| `Comment sentiment` | 1 (very positive) to 5 (very negative), grouped into three classes |
| Theme columns | Grouped into six themes |
| `Respondent ID` | Keeping each person's comments in either training or test data |

## Method

1. Remove blank comments and repeats. If repeats have different sentiment labels, use the most common one and drop ties.
2. Group the sentiment scores: 1 and 2 are positive, 3 is neutral, 4 and 5 are negative.
3. Hold back about 20% of respondents for a final test.
4. Train a TF-IDF and logistic regression model for each task, using words, two-word phrases and pieces of words. Compare settings with 5-fold cross-validation.
5. Next: fine-tune DistilBERT and compare it on the same test set.

## Results

F1 runs from 0 to 1, and the average counts every class equally. Cross-validation uses the training data. The final test uses people the models had never seen, and was run once, after all changes were finished.

| Sentiment | Cross-validation | Final test |
|---|---|---|
| Positive | 0.88 | 0.88 |
| Negative | 0.77 | 0.76 |
| Neutral | 0.40 | 0.37 |
| **Average** | **0.68** | **0.67** |

| Theme | Cross-validation | Final test |
|---|---|---|
| Access and waiting | 0.81 | 0.83 |
| Staff | 0.81 | 0.82 |
| Communication | 0.77 | 0.75 |
| Activities | 0.66 | 0.61 |
| Environment and food | 0.63 | 0.65 |
| Location and transport | 0.52 | 0.63 |
| **Average** | **0.70** | **0.72** |

The final test has 1,052 comments for sentiment and 1,060 for themes. Three themes have few test comments (Activities 27, Environment and food 46, Location and transport 61), so their scores are less certain.

**On a trust it has not seen**, the model does worse. Average F1 falls to about 0.60 for sentiment and 0.38 to 0.41 for themes. This is partly because one theme, Activities, appears in only one of the trusts.

See the [error analysis](reports/error_analysis.md) for where the models go wrong and what was tried.

## Limitations

- The data is UK feedback on NHS services. It may not work well for other countries or for aged care.
- Neutral is the weakest class. It has the fewest examples and includes mixed comments.
- The comments come from two trusts, so their services shape the themes.
- Labels are people's judgements, and some identical comments were scored differently.
- Predictions can be wrong. Don't use them to judge a person, staff member or service without reading the comments.

## Privacy

The comments describe real people's care. Please don't try to identify anyone. All example comments in the demo and tests are invented, and the app does not save what you type.

## Roadmap

- [x] Download and cleaning scripts
- [x] Baseline models and saved results
- [x] Tests and CI
- [x] Local Streamlit demo
- [x] Error analysis
- [x] Final test scores and version 1.0
- [ ] DistilBERT comparison

## Data citation

The source repository has no citation file, so this citation is based on its published details:

> The Strategy Unit and Nottinghamshire Healthcare NHS Foundation Trust, Clinical Development Unit Data Science Team (2023). *pxtextmining: Text Classification of Patient Experience feedback* [dataset `v6framework_230831.csv`]. Funded by NHS England. https://github.com/The-Strategy-Unit/pxtextmining (commit ba6c0a2, accessed 31 December 2026).

```bibtex
@misc{pxtextmining_v6_2023,
  author       = {{The Strategy Unit} and {Nottinghamshire Healthcare NHS Foundation Trust, Clinical Development Unit Data Science Team}},
  title        = {pxtextmining: Text Classification of Patient Experience feedback},
  year         = {2023},
  howpublished = {\url{https://github.com/The-Strategy-Unit/pxtextmining}},
  note         = {Dataset v6framework\_230831.csv, commit ba6c0a2, accessed 31 December 2026. Funded by NHS England}
}
```

## Data source and licence

This project uses open data: `v6framework_230831.csv` from [pxtextmining](https://github.com/The-Strategy-Unit/pxtextmining), an open source project funded by NHS England. Its authors say that two of the six participating NHS trusts agreed to make their data public.

pxtextmining is published under the [MIT licence](https://github.com/The-Strategy-Unit/pxtextmining/blob/ba6c0a2f10ca9bb3b964b72afe6047b463095c75/LICENSE), Copyright (c) 2021 NHS England. The repository does not state a separate licence for this CSV, so this project treats it as covered by the MIT licence. The Care Opinion data in the same repository has a different, non-commercial licence and is not used here.

The CSV is not stored in this repository. The download script fetches it from pxtextmining. If you share a copy, include the full MIT licence text with it.

The MIT licence above applies to pxtextmining, not to this project's own code, which has no licence.

This is an independent learning project and is not endorsed by the NHS.