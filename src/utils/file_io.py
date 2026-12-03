import json
import os
from datetime import datetime, timezone
from dateutil import parser as dateutil_parser
from src.logger import logger

PROCESSED_ARTICLES_FILE = os.path.join(os.getcwd(), "data", "processed_articles.json")
PIPELINE_STATE_FILE = os.path.join(os.getcwd(), "data", "pipeline_state.json")


def _ensure_processed_file():
    """Ensures the processed articles storage file exists."""
    try:
        os.makedirs(os.path.dirname(PROCESSED_ARTICLES_FILE), exist_ok=True)
        if not os.path.exists(PROCESSED_ARTICLES_FILE):
            with open(PROCESSED_ARTICLES_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f, indent=2)
    except Exception as exc:
        logger.error(f"Failed to initialize processed article storage: {exc}")


def load_processed_articles() -> list[dict]:
    """Loads processed article metadata from the JSON file."""
    _ensure_processed_file()
    try:
        with open(PROCESSED_ARTICLES_FILE, 'r', encoding='utf-8') as f:
            return json.load(f) or []
    except Exception as exc:
        logger.error(f"Failed to load processed article storage: {exc}")
        return []


def is_processed(url: str) -> bool:
    """Returns True when an article URL has already been processed."""
    return any(item.get("article_url") == url for item in load_processed_articles())


def mark_as_processed(article_metadata: dict) -> None:
    """Appends article metadata to the processed article storage."""
    _ensure_processed_file()
    try:
        processed = load_processed_articles()
        if any(item.get("article_url") == article_metadata.get("article_url") for item in processed):
            logger.info("Skipping already processed article")
            return

        processed.append(article_metadata)
        with open(PROCESSED_ARTICLES_FILE, 'w', encoding='utf-8') as f:
            json.dump(processed, f, indent=2)
        logger.info("Article marked as processed")
    except Exception as exc:
        logger.error(f"Failed to mark article as processed: {exc}")


def save_output(file_path: str, content: str):
    """Saves the output content to a given file path."""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        logger.info(f"Results successfully saved to {file_path}")
    except Exception as exc:
        logger.error(f"Failed to save results to {file_path}: {exc}")


def make_processed_entry(source_name: str, feed_url: str, article_url: str, title: str, publish_date: str) -> dict:
    """Builds a simple metadata entry for processed articles."""
    return {
        "source_name": source_name,
        "feed_url": feed_url,
        "article_url": article_url,
        "title": title,
        "publish_date": publish_date,
        "processed_timestamp": datetime.now(timezone.utc).isoformat()
    }


# --- Pipeline State Management ---

def _ensure_state_file():
    """Ensures the pipeline state file exists."""
    try:
        os.makedirs(os.path.dirname(PIPELINE_STATE_FILE), exist_ok=True)
        if not os.path.exists(PIPELINE_STATE_FILE):
            with open(PIPELINE_STATE_FILE, 'w', encoding='utf-8') as f:
                json.dump({"last_successful_run": None}, f, indent=2)
    except Exception as exc:
        logger.error(f"Failed to initialize pipeline state file: {exc}")


def get_last_successful_run() -> datetime | None:
    """Reads the last successful run timestamp from state file. Returns None on first run."""
    _ensure_state_file()
    try:
        with open(PIPELINE_STATE_FILE, 'r', encoding='utf-8') as f:
            state = json.load(f)
        ts = state.get("last_successful_run")
        if ts:
            return dateutil_parser.parse(ts)
        return None
    except Exception as exc:
        logger.error(f"Failed to read pipeline state: {exc}")
        return None


def update_last_successful_run(dt: datetime) -> None:
    """Writes the given datetime as the last successful run timestamp."""
    _ensure_state_file()
    try:
        with open(PIPELINE_STATE_FILE, 'w', encoding='utf-8') as f:
            json.dump({"last_successful_run": dt.isoformat()}, f, indent=2)
        logger.info(f"Pipeline state updated: last_successful_run = {dt.isoformat()}")
    except Exception as exc:
        logger.error(f"Failed to update pipeline state: {exc}")


def parse_publish_date(date_string: str) -> datetime | None:
    """Safely parses an RSS publish date string into a UTC-aware datetime."""
    if not date_string or date_string == "Unknown":
        return None
    try:
        dt = dateutil_parser.parse(date_string)
        # If the parsed datetime is naive (no timezone), assume UTC
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt
    except (ValueError, TypeError):
        return None
