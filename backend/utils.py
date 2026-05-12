from textblob import TextBlob
from PIL import Image
import numpy as np
import shap


# ---------------- IMAGE FEATURE ----------------
def extract_image_feature(image):
    try:
        img = Image.open(image).convert("RGB")
        img = img.resize((64, 64))

        arr = np.array(img)

        return float(arr.mean())

    except Exception as e:
        print("Image processing error:", e)
        return 0


# ---------------- TEXT FEATURES ----------------
def compute_features(text, rating):
    try:
        sentiment = TextBlob(text).sentiment.polarity
    except:
        sentiment = 0

    return {
        "sentiment": sentiment,
        "rating": rating
    }


# ---------------- EXPLANATION ----------------
def explain_prediction(text, features):
    reasons = []

    text_lower = text.lower()

    if len(text) < 20:
        reasons.append("Review is too short")

    if text_lower.count("very") > 2:
        reasons.append("Repeated word: very")

    if text_lower.count("good") > 3:
        reasons.append("Repeated word: good")

    if features.get("sentiment", 0) > 0.8:
        reasons.append("Overly positive sentiment")

    if features.get("user_activity", 0) > 5:
        reasons.append("High review activity detected")

    if features.get("image_present", 0) == 0:
        reasons.append("No image uploaded")

    if not reasons:
        return "Looks like a genuine review"

    return ", ".join(reasons)


# ---------------- SHAP EXPLAINABILITY ----------------
def get_top_shap_words(model, vectorizer, text):
    try:
        explainer = shap.Explainer(model, vectorizer.transform)

        shap_values = explainer([text])

        feature_names = vectorizer.get_feature_names_out()

        values = shap_values.values[0]

        top_indices = np.argsort(np.abs(values))[-5:]

        words = []

        for i in reversed(top_indices):
            if i < len(feature_names):
                words.append({
                    "word": feature_names[i],
                    "impact": round(float(values[i]), 3)
                })

        return words

    except Exception as e:
        print("SHAP ERROR:", e)
        return []