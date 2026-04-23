from textblob import TextBlob

def compute_features(text, rating):
    sentiment = TextBlob(text).sentiment.polarity

    return {
        "sentiment": sentiment,
        "rating": rating
    }


def explain_prediction(text, features):
    reasons = []

    if len(text) < 20:
        reasons.append("Short review")

    if text.count("very") > 2:
        reasons.append("Repetitive words")

    if features["sentiment"] > 0.5 and features["rating"] < 3:
        reasons.append("Sentiment-rating mismatch")

    if not reasons:
        return "Looks like a genuine review"

    return ", ".join(reasons)