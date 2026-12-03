import os
import sys
from datetime import datetime, timezone

# Ensure src is in the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.db.mongo import _mongo
from src.utils.file_io import parse_publish_date

def migrate():
    print("Starting migration of publish dates...")
    cursor = _mongo.articles.find({})
    updated_count = 0
    
    for doc in cursor:
        pub_date_str = doc.get("published_date")
        if pub_date_str:
            dt = parse_publish_date(pub_date_str)
            if dt:
                iso_str = dt.astimezone(timezone.utc).isoformat()
                _mongo.articles.update_one(
                    {"_id": doc["_id"]},
                    {"$set": {"published_iso": iso_str}}
                )
                updated_count += 1
            else:
                print(f"Could not parse date for article: {doc['_id']}")
        else:
            print(f"No published_date for article: {doc['_id']}")
            
    print(f"Migration completed. Updated {updated_count} articles.")

if __name__ == "__main__":
    migrate()
