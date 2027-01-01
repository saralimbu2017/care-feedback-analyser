# Error analysis

This report covers where the baseline models go wrong, one change that helped, and what still does not work. All scores are F1 from 5-fold cross-validation on the training data, from before the final test. The final test scores are in the [README](../README.md). No patient comments are quoted.

## Main findings

- Clear positive and negative comments are handled well. Neutral comments are not.
- Comments with a contrast word such as "but" are wrong about twice as often as others.
- Adding pieces of words as clues improved both models, but neutral is still weak.
- Themes do not transfer reliably to an NHS trust that the model has not seen.

## Where the first baseline went wrong

The first baseline used whole words and two-word phrases. It got 976 of 4,325 sentiment predictions wrong (23%).

| Correct sentiment | Predicted negative | Predicted neutral | Predicted positive |
|---|---|---|---|
| Negative | **988** | 182 | 88 |
| Neutral | 166 | **202** | 123 |
| Positive | 192 | 225 | **2,159** |

Only 202 of 491 neutral comments were found (41%).

| Type of comment | Comments | Wrong |
|---|---|---|
| Has "but", "however", "although", "though" or "except" | 348 | 41% |
| Has none of these words | 3,977 | 21% |
| 3 words or fewer | 507 | 23% |
| 4 to 10 words | 1,691 | 19% |
| 11 to 30 words | 1,574 | 25% |
| More than 30 words | 553 | 27% |

## Reasons, from reading a sample

I read 19 mistakes from the first baseline, chosen at random, and gave each one a main reason.

| Reason | Count |
|---|---|
| Mixed: good and bad points, or praise and a problem, together | 7 |
| No clear opinion word: it mostly describes what happened | 4 |
| Negation: "no" or "can't" changes the meaning | 2 |
| A strong word that the model had not learned | 1 |
| Too short to judge | 1 |
| The label looks wrong | 1 |
| Other | 3 |

Mixed comments were the most common type. This is a small sample, so it shows a pattern and not exact percentages.

I also compared my reasons with the word weights. Some of my guesses were wrong. Worrying words such as "problem" were not always the cause: in comments with no clear opinion word, everyday words such as "to" and "call" often tipped the result.

After word pieces were added, 5 of these 19 were predicted correctly.

## What I tried

| Change | Sentiment average | Decision |
|---|---|---|
| First baseline | 0.66 | Starting point |
| Make neutral easier or harder to choose | 0.65 to 0.66 | No gain |
| Stronger or weaker penalty on large weights | 0.66 | No gain |
| Add three-word phrases | 0.66 | No gain |
| **Add pieces of words (2 to 5 letters)** | **0.675** | **Kept** |
| Word pieces, plus a clue for words such as "but" | 0.681 | Not kept: more mistakes on comments with those words |
| Word pieces, plus marking the words after "but" | 0.674 | Not kept: no gain |
| Word pieces, plus marking the words after "no" or "can't" | 0.680 | Not kept: the gain is too small for the extra code |

These are averages over five different ways of dividing the training data. Adding word pieces also raised the themes average from 0.68 to 0.71, averaged over three.

## Scores before and after the change

These come from the fixed folds that `train.py` uses, so they differ slightly from the averages above.

| | Before | After |
|---|---|---|
| **Sentiment average** | **0.67** | **0.68** |
| Positive | 0.87 | 0.88 |
| Negative | 0.76 | 0.77 |
| Neutral | 0.37 | 0.40 |
| **Themes average** | **0.67** | **0.70** |
| Staff | 0.79 | 0.81 |
| Access and waiting | 0.80 | 0.81 |
| Communication | 0.70 | 0.77 |
| Environment and food | 0.60 | 0.63 |
| Location and transport | 0.50 | 0.52 |
| Activities | 0.63 | 0.66 |

Sentiment mistakes fell from 976 to 919. The sentiment gain is small. The themes gain is clearer.

This is the table for the improved model. It is what `evaluate.py` prints now.

| Correct sentiment | Predicted negative | Predicted neutral | Predicted positive |
|---|---|---|---|
| Negative | **1,012** | 158 | 88 |
| Neutral | 160 | **213** | 118 |
| Positive | 186 | 209 | **2,181** |

It finds 213 of 491 neutral comments (43%), up from 202 (41%).

## On a trust the model has not seen

These scores are for the improved models.

| Trained on, tested on | Sentiment | Themes |
|---|---|---|
| NEAS, NHFT | 0.60 | 0.38 |
| NHFT, NEAS | 0.61 | 0.41 |

Location and transport scores below 0.10 in both directions, because nearly all of its comments come from NEAS. Activities scores 0, because NEAS has no comments on that theme.

## Limits

- Neutral is still weak, at 0.40. It has the fewest examples and includes mixed comments.
- The model counts words and pieces of words. It does not understand a whole sentence, so contrast ("but") and negation ("can't") can confuse it.
- With only two trusts, these results may not hold elsewhere.
- The model should not be used to judge a person or service without reading the comments.

## Next

DistilBERT reads words in context, so it may handle mixed comments better. Version 2 will test this on the same data split.