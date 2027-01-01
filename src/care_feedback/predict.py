import joblib

from care_feedback.clean import THEMES


def load():
    return joblib.load("models/sentiment.joblib"), joblib.load("models/themes.joblib")


def predict(text, models, unsure_below=0.5):
    sentiment, themes = models
    chances = dict(zip(sentiment.classes_, sentiment.predict_proba([text])[0]))
    best = max(chances, key=chances.get)
    found = [t for t, p in zip(THEMES, themes.predict_proba([text])[0]) if p >= 0.5]
    return {
        "sentiment": best if chances[best] >= unsure_below else "unsure",
        "confidence": round(float(chances[best]), 2),
        "themes": found,
    }