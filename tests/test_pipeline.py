import pandas as pd

from care_feedback.clean import THEMES, clean, load_clean
from care_feedback.split import split

_ALL_THEME_COLS = [col for cols in THEMES.values() for col in cols]


def _raw(respondent_ids, texts, sentiments):
    n = len(respondent_ids)
    data = {
        "Respondent ID": respondent_ids,
        "Trust": ["T"] * n,
        "FFT answer": texts,
        "Comment sentiment": sentiments,
        "Labelling not possible": [float("nan")] * n,
    }
    for col in _ALL_THEME_COLS:
        data[col] = [float("nan")] * n
    return pd.DataFrame(data)


def test_blank_removed_and_duplicates_merged():
    raw = _raw(
        respondent_ids=["R1", "R2", "R3", "R4"],
        texts=["Hello World", "hello world", "  Hello  World  ", ""],
        sentiments=[1, 1, 1, 1],
    )
    df = clean(raw)
    assert len(df) == 1


def test_tied_sentiment_is_null():
    raw = _raw(
        respondent_ids=["R1", "R2"],
        texts=["Same comment", "Same comment"],
        sentiments=[1, 5],  # positive vs negative: tied
    )
    df = clean(raw)
    assert len(df) == 1
    assert pd.isna(df["sentiment"].iloc[0])


def test_split_disjoint_and_nonempty():
    n = 50
    raw = _raw(
        respondent_ids=[f"R{i}" for i in range(n)],
        texts=[f"unique comment {i}" for i in range(n)],
        sentiments=[1] * n,
    )
    df = clean(raw)
    train, test = split(df)

    assert len(train) > 0, "train is empty"
    assert len(test) > 0, "test is empty"
    assert len(train) + len(test) == len(df)
    assert set(train["respondent"]).isdisjoint(set(test["respondent"]))
    assert set(train["text"]).isdisjoint(set(test["text"]))


def test_na_text_survives_save_load(tmp_path):
    raw = _raw(
        respondent_ids=["R1"],
        texts=["N/A"],
        sentiments=[1],
    )
    df = clean(raw)
    out = tmp_path / "comments.csv"
    df.to_csv(out, index=False)
    loaded = load_clean(out)
    assert loaded["text"].iloc[0] == "N/A"
