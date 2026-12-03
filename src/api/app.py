import os
import sys

# Ensure src is in the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from flask import Flask, jsonify, request
from flask_cors import CORS
from bson import ObjectId
from src.db.mongo import _mongo

app = Flask(__name__)
CORS(app)

def serialize_article(article):
    """Convert MongoDB _id to string for JSON serialization."""
    if not article:
        return None
    article["_id"] = str(article["_id"])
    return article

VALID_CATEGORIES = {"Technology", "Business", "Sports", "Entertainment", "Science", "World"}

@app.route("/api/articles", methods=["GET"])
def get_articles():
    if _mongo.articles is None:
        return jsonify({"error": "Database not connected"}), 500

    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 12))
    skip = (page - 1) * limit

    # Build MongoDB query filter from optional params
    query = {}

    # Category filtering
    category = request.args.get("category")
    if category:
        if category not in VALID_CATEGORIES:
            return jsonify({"error": f"Invalid category. Must be one of: {', '.join(sorted(VALID_CATEGORIES))}"}), 400
        query["category"] = category

    # Text search (case-insensitive substring match on rewritten title and article)
    search = request.args.get("search")
    if search:
        search_regex = {"$regex": search, "$options": "i"}
        query["$or"] = [
            {"rewritten_title": search_regex},
            {"rewritten_article": search_regex}
        ]

    # Sort by published_iso descending to get the newest articles first based on actual publish time
    cursor = _mongo.articles.find(query).sort("published_iso", -1).skip(skip).limit(limit)
    
    articles = [serialize_article(doc) for doc in cursor]
    total = _mongo.articles.count_documents(query)
    
    return jsonify({
        "articles": articles,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": (total + limit - 1) // limit
    })

@app.route("/api/articles/<article_id>", methods=["GET"])
def get_article(article_id):
    if _mongo.articles is None:
        return jsonify({"error": "Database not connected"}), 500
        
    try:
        doc = _mongo.articles.find_one({"_id": ObjectId(article_id)})
        if not doc:
            return jsonify({"error": "Article not found"}), 404
        return jsonify(serialize_article(doc))
    except Exception as e:
        return jsonify({"error": str(e)}), 400

if __name__ == "__main__":
    # Run the Flask app on port 5000
    app.run(host="0.0.0.0", port=5000, debug=True)
