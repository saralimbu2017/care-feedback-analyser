import numpy as np

from care_feedback.clean import THEMES
from care_feedback.train import CLASSES, make_model, score

# ---------------------------------------------------------------------------
# score() tests
# ---------------------------------------------------------------------------

def test_score_all_correct_sentiment():
    y =    ["positive", "positive", "neutral", "neutral", "negative", "negative"]
    pred = ["positive", "positive", "neutral", "neutral", "negative", "negative"]
    s = score(y, pred, "sentiment")
    assert s["average"] == 1.0
    assert s["positive"] == 1.0
    assert s["neutral"] == 1.0
    assert s["negative"] == 1.0


def test_score_one_class_wrong_names():
    # Predict everything as "neutral" → positive and negative get F1 of 0.
    y =    ["positive", "positive", "neutral", "neutral", "negative", "negative"]
    pred = ["neutral",  "neutral",  "neutral", "neutral", "neutral",  "neutral"]
    s = score(y, pred, "sentiment")
    assert s["positive"] == 0.0
    assert s["negative"] == 0.0
    # neutral has some true positives so its F1 > 0
    assert s["neutral"] > 0.0
    # All three class names must be present
    for cls in CLASSES:
        assert cls in s


# ---------------------------------------------------------------------------
# Shared invented data: words repeated across ≥3 comments so min_df=3 keeps them.
# ---------------------------------------------------------------------------

_TEXTS = [
    # positive (3 rows)
    "staff nurse doctor kind helpful",
    "nurse doctor kind staff helpful",
    "doctor kind helpful nurse staff",
    # neutral (3 rows)
    "wait time appointment average okay",
    "time appointment wait okay average",
    "appointment wait time average okay",
    # negative (3 rows)
    "rude slow poor staff terrible",
    "slow poor rude terrible staff",
    "poor rude terrible slow staff",
]
_LABELS = ["positive"] * 3 + ["neutral"] * 3 + ["negative"] * 3


# ---------------------------------------------------------------------------
# make_model("sentiment") tests
# ---------------------------------------------------------------------------

def test_make_model_sentiment_predicts_valid_class():
    model = make_model("sentiment")
    model.fit(_TEXTS, _LABELS)
    pred = model.predict(["kind nurse helpful staff doctor"])
    assert pred[0] in CLASSES


def test_make_model_sentiment_learns_positive():
    model = make_model("sentiment")
    model.fit(_TEXTS, _LABELS)
    assert model.predict(["kind nurse helpful doctor staff"])[0] == "positive"


# ---------------------------------------------------------------------------
# make_model("themes") tests
#
# 18 samples: 3 per theme; each word appears exactly 3 times → kept by min_df=3.
# ---------------------------------------------------------------------------

_THEME_NAMES = list(THEMES)

_THEME_TEXTS = [
    # Staff (3×)
    "staff nurse doctor patient helpful",
    "nurse doctor patient staff kind",
    "doctor patient staff nurse care",
    # Access and waiting (3×)
    "wait appointment access queue long",
    "appointment access wait queue slow",
    "access wait appointment queue time",
    # Communication (3×)
    "communication information explained clearly told",
    "information clearly communication told explained",
    "clearly communication information explained told",
    # Environment and food (3×)
    "clean food environment ward facilities",
    "food environment clean facilities ward",
    "environment clean food ward facilities",
    # Location and transport (3×)
    "location transport parking distance walk",
    "transport parking location walk distance",
    "parking location transport distance walk",
    # Activities (3×)
    "activities entertainment leisure outdoor garden",
    "entertainment leisure activities garden outdoor",
    "leisure activities entertainment outdoor garden",
]

_THEME_Y = np.zeros((18, 6), dtype=int)
for _i in range(3):
    _THEME_Y[_i,      0] = 1   # Staff
    _THEME_Y[3 + _i,  1] = 1   # Access and waiting
    _THEME_Y[6 + _i,  2] = 1   # Communication
    _THEME_Y[9 + _i,  3] = 1   # Environment and food
    _THEME_Y[12 + _i, 4] = 1   # Location and transport
    _THEME_Y[15 + _i, 5] = 1   # Activities


def test_make_model_themes_gives_one_value_per_theme():
    model = make_model("themes")
    model.fit(_THEME_TEXTS, _THEME_Y)
    pred = model.predict(["nurse staff doctor patient"])
    # One output per theme, each is 0 or 1
    assert pred.shape == (1, len(_THEME_NAMES))
    assert all(v in (0, 1) for v in pred[0])
