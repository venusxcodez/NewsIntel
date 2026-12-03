import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.db.mongo import _mongo
import json

articles = list(_mongo.articles.find().sort("created_at", -1).limit(5))
print("created_at -1 (descending) -> Top 5:")
for a in articles:
    print(f"Title: {a.get('original_title')[:30]} | Pub: {a.get('published_date')} | Created: {a.get('created_at')}")

articles_asc = list(_mongo.articles.find().sort("created_at", 1).limit(5))
print("\ncreated_at 1 (ascending) -> Top 5:")
for a in articles_asc:
    print(f"Title: {a.get('original_title')[:30]} | Pub: {a.get('published_date')} | Created: {a.get('created_at')}")

