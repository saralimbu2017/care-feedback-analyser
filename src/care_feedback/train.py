import argparse
import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import make_pipeline, make_union

from care_feedback.clean import THEMES, load_clean
from care_feedback.split import split

CLASSES = ["positive", "neutral", "negative"]


def make_model(task):
    words = TfidfVectorizer(ngram_range=(1, 2), min_df=3, sublinear_tf=True)
    # Pieces of words, so "wait", "waited" and typos share clues.
    pieces = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(2, 5), min_df=3, sublinear_tf=True
    )
    classifier = LogisticRegression(class_weight="balanced", max_iter=3000)
    if task == "themes":
        classifier = OneVsRestClassifier(classifier)
    return make_pipeline(make_union(words, pieces), classifier)


def score(y, predicted, task):
    """Return {'average': F1, <class>: F1, ...} rounded to 3 decimal places."""
    if task == "themes":
        names = list(THEMES)
        per_class = f1_score(y, predicted, average=None, zero_division=0)
        avg = f1_score(y, predicted, average="macro", zero_division=0)
    else:
        names = CLASSES
        # Pass labels= so each score lines up with its name even if a class
        # is absent from the predictions.
        per_class = f1_score(
            y, predicted, labels=CLASSES, average=None, zero_division=0
        )
        avg = f1_score(
            y, predicted, labels=CLASSES, average="macro", zero_division=0
        )

    result = {"average": round(float(avg), 3)}
    for name, f1 in zip(names, per_class):
        result[name] = round(float(f1), 3)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--final",
        action="store_true",
        help="Also score the held-out test set. Use only at step 8.",
    )
    args = parser.parse_args()

    df = load_clean()
    train_df, test_df = split(df)

    Path("models").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)

    theme_cols = list(THEMES)
    all_scores = {}

    for task in ("sentiment", "themes"):
        if task == "sentiment":
            train_rows = train_df[train_df["sentiment"].notna()].copy()
            X_train = train_rows["text"].fillna("")
            y_train = train_rows["sentiment"]
        else:
            labeled = train_df[theme_cols].notna().any(axis=1)
            train_rows = train_df[labeled].copy()
            X_train = train_rows["text"].fillna("")
            y_train = train_rows[theme_cols].fillna(0).astype(int).to_numpy()

        groups = train_rows["respondent"].to_numpy()
        model = make_model(task)

        predicted = cross_val_predict(
            model, X_train, y_train,
            groups=groups, cv=GroupKFold(5),
        )
        task_scores = {"cross_validation": score(y_train, predicted, task)}

        model.fit(X_train, y_train)
        joblib.dump(model, f"models/{task}.joblib")

        if args.final:
            if task == "sentiment":
                test_rows = test_df[test_df["sentiment"].notna()].copy()
                X_test = test_rows["text"].fillna("")
                y_test = test_rows["sentiment"]
            else:
                labeled_test = test_df[theme_cols].notna().any(axis=1)
                test_rows = test_df[labeled_test].copy()
                X_test = test_rows["text"].fillna("")
                y_test = test_rows[theme_cols].fillna(0).astype(int).to_numpy()
            task_scores["test"] = score(y_test, model.predict(X_test), task)

        all_scores[task] = task_scores

    Path("reports/metrics.json").write_text(json.dumps(all_scores, indent=2))
    print(json.dumps(all_scores, indent=2))
