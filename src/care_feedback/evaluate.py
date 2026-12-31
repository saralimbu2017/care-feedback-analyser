import pandas as pd
from sklearn.model_selection import GroupKFold, cross_val_predict

from care_feedback.clean import THEMES, load_clean
from care_feedback.split import split
from care_feedback.train import make_model, score

if __name__ == "__main__":
    train, _ = split(load_clean())
    train = train.dropna(subset="sentiment")
    guess = cross_val_predict(
        make_model("sentiment"), train["text"], train["sentiment"],
        groups=train["respondent"], cv=GroupKFold(5),
    )
    print(pd.crosstab(train["sentiment"], guess, colnames=["predicted"]))

    # Saved in data/, which is never committed, because it holds real comments.
    wrong = train.assign(predicted=guess)
    wrong = wrong[wrong["sentiment"] != wrong["predicted"]]
    wrong.to_csv("data/processed/mistakes.csv", index=False)

    targets = {"sentiment": "sentiment", "themes": list(THEMES)}
    for home, away in [("NEAS", "NHFT"), ("NHFT", "NEAS")]:
        fit, new = train[train["trust"] == home], train[train["trust"] == away]
        for task, target in targets.items():
            model = make_model(task).fit(fit["text"], fit[target])
            print(f"{home} to {away}:", task, score(new[target], model.predict(new["text"]), task))