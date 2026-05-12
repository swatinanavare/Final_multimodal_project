import streamlit as st
import requests
import pandas as pd
import matplotlib.pyplot as plt

# PAGE CONFIG
st.set_page_config(page_title="Fake Review Detector", layout="centered")

# TITLE
st.markdown("<h1 style='text-align:center;'> Multimodal Fake Review Detection</h1>", unsafe_allow_html=True)

# ---------------- INPUT ----------------
st.subheader("Enter Review Details")

text = st.text_area("Review Text")
rating = st.slider("Rating", 1, 5)
username = st.text_input("Username")
image = st.file_uploader("Upload Image", type=["jpg", "png", "jpeg"])

# Preview image
if image:
    st.image(image, width=200)

# ---------------- ANALYZE ----------------
if st.button("Analyze"):
    if text.strip() == "":
        st.warning("Please enter review text")
    else:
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
                st.success("Analysis Complete")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Prediction", result["prediction"])
                    st.metric("Trust Score", result["trust_score"])

                with col2:
                    st.metric("Sentiment", round(result["sentiment"], 2))
                    st.metric("User Activity", result.get("user_activity", 0))

                st.info(result["explanation"])
                # ---------------- SHAP WORDS ----------------
                if "top_words" in result:

                 st.subheader("Top Influential Words")

                 shap_df = pd.DataFrame(result["top_words"])

                 if len(shap_df) > 0:
                  st.dataframe(shap_df)

                  st.bar_chart(
                   shap_df.set_index("word")["impact"]
        )

        except Exception as e:
            st.error(f"Error: {e}")

# ---------------- DASHBOARD ----------------
st.markdown("---")
st.header(" Dashboard")

try:
    res = requests.get("http://127.0.0.1:5000/all_reviews")
    data = res.json()

    if isinstance(data, dict) and "error" in data:
        st.error(data["error"])

    elif len(data) > 0:
        df = pd.DataFrame(data)

        # FIX DATE ISSUE ✅
        if "created_at" in df.columns:
            df["created_at"] = pd.to_datetime(
                df["created_at"],
                format="mixed",
                errors="coerce"
            )

        # FILTER
        option = st.selectbox("Filter", ["All", "Fake", "Real"])
        if option != "All":
            df = df[df["prediction"] == option]

        # METRICS
        st.subheader("Summary")

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Reviews", len(df))
        col2.metric("Fake", len(df[df["prediction"] == "Fake"]))
        col3.metric("Real", len(df[df["prediction"] == "Real"]))

        # GRAPH SELECTOR
        graph = st.selectbox("Select Graph", [
            "Bar Chart",
            "Pie Chart",
            "Trust Score",
            "Sentiment",
            "User Activity",
            "Review Length",
            "Reviews Over Time"
        ])

        # GRAPHS
        if graph == "Bar Chart":
            st.bar_chart(df["prediction"].value_counts())

        elif graph == "Pie Chart":
            fig, ax = plt.subplots()
            df["prediction"].value_counts().plot.pie(autopct="%1.1f%%", ax=ax)
            ax.set_ylabel("")
            st.pyplot(fig)

        elif graph == "Trust Score":
            st.bar_chart(df["trust_score"])

        elif graph == "Sentiment":
            st.bar_chart(df["sentiment"])

        elif graph == "User Activity":
            if "user_activity" in df.columns:
                st.bar_chart(df["user_activity"])

        elif graph == "Review Length":
            if "review_length" in df.columns:
                st.bar_chart(df["review_length"])

        elif graph == "Reviews Over Time":
            if "created_at" in df.columns:
                df["date"] = df["created_at"].dt.date
                time_data = df.groupby("date").size()
                st.line_chart(time_data)

        # TABLE
        st.subheader("Stored Reviews")
        st.dataframe(df)

        # DOWNLOAD
        st.download_button("Download CSV", df.to_csv(index=False), "reviews.csv")

    else:
        st.warning("No data found")

except Exception as e:
    st.error(f"Dashboard error: {e}")