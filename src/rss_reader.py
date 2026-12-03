import feedparser
from src.logger import logger

def fetch_articles_from_feed(feed_url: str) -> list[dict]:
    """
    Fetches the latest articles from an RSS feed and returns their metadata.
    """
    try:
        feed = feedparser.parse(feed_url)
        source_name = feed.feed.get('title', feed_url)
        
        articles = []
        for entry in feed.entries:
            publish_date = entry.get('published', entry.get('updated', 'Unknown'))
            articles.append({
                "source_name": source_name,
                "feed_url": feed_url,
                "article_url": entry.link,
                "title": entry.title,
                "publish_date": publish_date
            })
        return articles
    except Exception as exc:
        logger.error(f"Error reading RSS feed {feed_url}: {exc}")
        return []
