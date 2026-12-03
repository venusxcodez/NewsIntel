import os
import joblib
from src.logger import logger

# Resolve paths to the trained model artifacts
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_VECTORIZER_PATH = os.path.join(_BASE_DIR, "ml", "tfidf_vectorizer.pkl")
_CLASSIFIER_PATH = os.path.join(_BASE_DIR, "ml", "news_classifier.pkl")

# Load once at module import time so they are reused across all articles
try:
    _vectorizer = joblib.load(_VECTORIZER_PATH)
    _classifier = joblib.load(_CLASSIFIER_PATH)
    logger.info("News classifier loaded successfully")
except Exception as e:
    logger.error(f"Failed to load news classifier: {e}")
    _vectorizer = None
    _classifier = None


def predict_category(rewritten_title: str, rewritten_article: str) -> tuple:
    """
    Classify a rewritten article using the pre-trained TF-IDF + Multinomial Naive Bayes model.

    Args:
        rewritten_title: The AI-rewritten article title.
        rewritten_article: The AI-rewritten article body.

    Returns:
        A tuple of (category, confidence).
        Falls back to ("Uncategorized", 0.0) if the classifier is unavailable.
    """
    if _vectorizer is None or _classifier is None:
        logger.warning("Classifier not available, skipping categorization")
        return "Uncategorized", 0.0

    # Combine title + article using the same structure used during training
    text = rewritten_title + " " + rewritten_article

    # Transform (NOT fit) using the already-trained vectorizer
    text_tfidf = _vectorizer.transform([text])

    # Predict category
    predicted = _classifier.predict(text_tfidf)[0]

    # Get confidence from predict_proba
    proba = _classifier.predict_proba(text_tfidf)[0]
    class_idx = list(_classifier.classes_).index(predicted)
    confidence = float(proba[class_idx])

    return predicted, confidence
