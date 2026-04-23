import streamlit as st
import requests
import pandas as pd

st.set_page_config(page_title="Fake Review Detector", layout="centered")

st.title("Multimodal Fake Review Detection System")

# INPUTS
text = st.text_area(" Review Text")
rating = st.slider(" Rating", 1, 5)
username = st.text_input(" Username")
image = st.file_uploader(" Upload Image", type=["jpg", "png", "jpeg"])

# ANALYZE
if st.button("Analyze"):
    try:
        res = requests.post(
            "http://127.0.0.1:5000/predict",
            data={
                "text": text,
                "rating": rating,
                "username": username
            },
            files={"image": image} if image else None
        )

        result = res.json()

        if "error" in result:
            st.error(result["error"])
        else:
            st.success("Analysis Complete ")
            st.write(result)

    except Exception as e:
        st.error(str(e))


# DASHBOARD
st.header(" Dashboard")

try:
    res = requests.get("http://127.0.0.1:5000/all_reviews")
    data = res.json()

    if len(data) > 0:
        df = pd.DataFrame(data)

        st.dataframe(df)

        st.bar_chart(df["prediction"].value_counts())
        st.bar_chart(df["trust_score"])

    else:
        st.warning("No data yet")

except:
    st.error("Error loading dashboard")