from pathlib import Path

import pandas as pd

from care_feedback.download import RAW

CLEAN = Path("data/processed/comments.csv")
SENTIMENT = {1: "positive", 2: "positive", 3: "neutral", 4: "negative", 5: "negative"}
THEMES = {
    "Staff": [
        "Staff manner & personal attributes", "Number & deployment of staff",
        "Staff responsiveness", "Staff continuity", "Competence & training",
    ],
    "Access and waiting": [
        "Contacting services", "Appointment arrangements",
        "Appointment method", "Timeliness of care",
    ],
    "Communication": [
        "Unspecified communication",
        "Staff listening, understanding & involving patients",
        "Information directly from staff during care",
        "Information provision & guidance",
        "Being kept informed, clarity & consistency of information",
        "Interaction with family/ carers",
    ],
    "Environment and food": [
        "Cleanliness, tidiness & infection control", "Sensory experience",
        "Environment & Facilities", "Food & drink provision & facilities",
        "Provision of medical equipment",
    ],
    "Location and transport": [
        "Service location", "Transport to/ from services", "Parking",
    ],
    "Activities": ["Activities & access to fresh air", "Electronic entertainment"],
}


def most_common(labels):
    """Return the most common label, or None for a tie or no labels."""
    top = labels.mode()
    return top.iloc[0] if len(top) == 1 else None


def clean(raw):
    df = pd.DataFrame({
        "respondent": raw["Respondent ID"].astype(str),
        "trust": raw["Trust"],
        "text": raw["FFT answer"].astype("string").str.strip(),
        "sentiment": pd.to_numeric(raw["Comment sentiment"], errors="coerce").map(SENTIMENT),
    })
    labelled = raw["Labelling not possible"].isna()
    for theme, columns in THEMES.items():
        df[theme] = raw[columns].notna().any(axis=1).astype(float).where(labelled)

    df = df[df["text"].fillna("") != ""]
    key = df["text"].str.lower().str.replace(r"\s+", " ", regex=True)
    rules = {"respondent": "first", "trust": "first", "text": "first", "sentiment": most_common}
    df = df.groupby(key, sort=False).agg(rules | {t: "mean" for t in THEMES})
    for theme in THEMES:  # after a tie, keep the theme
        df[theme] = (df[theme] >= 0.5).astype(float).where(df[theme].notna())
    return df.reset_index(drop=True)


def load_clean(path=CLEAN):
    """Read the cleaned file, keeping comments such as "N/A" as text."""
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


if __name__ == "__main__":
    df = clean(pd.read_csv(RAW, low_memory=False))
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN, index=False)
    print(df["sentiment"].value_counts())
    print(df[list(THEMES)].sum())
    print("Theme rows:", df["Staff"].notna().sum())