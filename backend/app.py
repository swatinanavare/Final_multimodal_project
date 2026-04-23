from flask import Flask, request, jsonify
import pickle
import os
from utils import compute_features, explain_prediction
from database import insert_review, fetch_reviews

print("Starting Flask Server...")

app = Flask(__name__)# creation of flask application instance

# Load model safely
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model = pickle.load(open(os.path.join(BASE_DIR, "../model/model.pkl"), "rb"))
vectorizer = pickle.load(open(os.path.join(BASE_DIR, "../model/vectorizer.pkl"), "rb"))


@app.route("/")
def home():
    return "API Running "


#  MULTIMODAL PREDICT
@app.route("/predict", methods=["POST"])
def predict():
    try:
        # FORM DATA (important for image upload)
        text = request.form.get("text")
        rating = int(request.form.get("rating"))
        username = request.form.get("username")

        # Image
        image = request.files.get("image")
        image_flag = 1 if image else 0

        # Features
        features = compute_features(text, rating)

        # Add multimodal features
        features["review_length"] = len(text)
        features["username_length"] = len(username) if username else 0
        features["image_present"] = image_flag

        # Model prediction (text-based)
        vec = vectorizer.transform([text])
        prob = model.predict_proba(vec)[0][1]
        pred = "Fake" if prob > 0.5 else "Real"

        trust = int((1 - prob) * 100)

        explanation = explain_prediction(text, features)

        # Save to DB
        insert_review(
            text, pred, trust, features["sentiment"],
            username, image_flag, len(text)
        )

        return jsonify({
            "prediction": pred,
            "trust_score": trust,
            "sentiment": features["sentiment"],
            "image_used": image_flag,
            "explanation": explanation
        })

    except Exception as e:
        return jsonify({"error": str(e)})


@app.route("/all_reviews")
def all_reviews():
    try:
        data = fetch_reviews()
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == "__main__":
    app.run(debug=True, port=5000)