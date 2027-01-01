import streamlit as st

from care_feedback.predict import load, predict

EXAMPLES = [
    "The nurse was kind, but I waited two hours.",
    "Lovely staff who explained everything clearly.",
    "Nobody answered the phone and my appointment was cancelled.",
]

st.title("Care Feedback Analyser")
st.caption(
    "A learning project trained on UK NHS feedback. It can be wrong, and it has not "
    "been tested on aged care. Comments are not saved. Not endorsed by the NHS."
)
models = st.cache_resource(load)()
example = st.selectbox("Try an invented example", EXAMPLES)
text = st.text_area("Or write your own (please leave out personal details)", example)

if st.button("Analyse") and text.strip():
    result = predict(text, models)
    st.metric("Sentiment", result["sentiment"], f"{result['confidence']:.0%} confidence", delta_color="off")
    st.write("**Themes:**", ", ".join(result["themes"]) or "none found")