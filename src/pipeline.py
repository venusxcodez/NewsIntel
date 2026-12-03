import os
import time
from datetime import datetime, timezone
from src.config import RSS_FEEDS, REWRITER_MODE, MODEL_NAME, RESULTS_DIR
from src.rss_reader import fetch_articles_from_feed
from src.article_extractor import extract_article
from src.models.model_factory import get_model
from src.utils.file_io import (
    save_output,
    get_last_successful_run, update_last_successful_run, parse_publish_date
)
from src.db.mongo import article_exists, save_article
from src.classifier import predict_category
from src.logger import logger

def run_pipeline():
    pipeline_start_time = time.time()
    run_stats = {
        "feeds_checked": 0,
        "articles_fetched": 0,
        "articles_skipped_duplicate": 0,
        "articles_skipped_old": 0,
        "articles_processed": 0,
        "mongodb_inserted": 0,
        "mongodb_existing": 0,
        "extraction_failures": 0,
        "rewrite_failures": 0,
        "headings_extracted": 0,
        "tables_extracted": 0,
        "summary_points_generated": 0
    }
    logger.info("Starting NewsIntel pipeline...")
    
    # 1. Read last successful run timestamp
    last_run = get_last_successful_run()
    if last_run:
        logger.info(f"Last successful run: {last_run.isoformat()}")
    else:
        logger.info("Last successful run: None (first run)")

    # ==========================================================
    # PHASE 1: Discover — inspect ALL feeds, collect candidates
    # ==========================================================
    new_articles = []

    for i, feed_url in enumerate(RSS_FEEDS, 1):
        run_stats["feeds_checked"] += 1
        logger.info(f"Inspecting feed {i}/{len(RSS_FEEDS)}: {feed_url}")
        
        try:
            articles = fetch_articles_from_feed(feed_url)
            run_stats["articles_fetched"] += len(articles)
        except Exception as exc:
            logger.error(f"Feed failed: {feed_url} — {exc}")
            continue

        logger.info(f"Candidate articles found: {len(articles)}")
        
        for article in articles:
            article_url = article["article_url"]
            
            # --- Timestamp check ---
            article_dt = parse_publish_date(article["publish_date"])
            
            if article_dt and last_run:
                if article_dt <= last_run:
                    run_stats["articles_skipped_old"] += 1
                    logger.info(f"Article older than last run: {article['title'][:60]}")
                    continue
                else:
                    logger.info(f"Article newer than last run: {article['title'][:60]}")
            
            # --- Duplicate check (MongoDB) ---
            if article_exists(article_url):
                run_stats["articles_skipped_duplicate"] += 1
                logger.info(f"Skipping already processed article in MongoDB: {article['title'][:60]}")
                continue

            new_articles.append(article)

    logger.info(f"New articles found across all feeds: {len(new_articles)}")

    if not new_articles:
        logger.info("No new articles to process.")
        update_last_successful_run(datetime.now(timezone.utc))
        logger.info("Pipeline completed successfully.")
        print_summary(run_stats, pipeline_start_time)
        return

    # ==========================================================
    # PHASE 2: Process ALL new articles
    # ==========================================================
    try:
        model = get_model(REWRITER_MODE, MODEL_NAME)
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        return

    # Sort by publish date ascending so oldest articles are processed first.
    # This guarantees that the absolute newest articles get the newest created_at timestamps in the DB.
    new_articles.sort(
        key=lambda a: parse_publish_date(a["publish_date"]) or datetime.min.replace(tzinfo=timezone.utc),
        reverse=False
    )

    logger.info(f"Processing all {len(new_articles)} new articles")

    for idx, article in enumerate(new_articles, 1):
        run_stats["articles_processed"] += 1
        article_url = article["article_url"]
        logger.info(f"Processing article {idx}/{len(new_articles)}: {article['title'][:80]}")

        article_data = extract_article(article_url)
        
        if not article_data or not article_data['text']:
            run_stats["extraction_failures"] += 1
            logger.warning(f"Extraction failed for {article_url}")
            continue
            
        original_title = article_data['title']
        original_text = article_data['text']
        # Extract author directly since it's already formatted as a string in article_extractor.py
        author = article_data.get('authors', "")
        
        logger.info("Rewriting article...")
        try:
            # Pass heading texts so the model can strip them from input
            # (headings are rendered separately by the frontend)
            heading_texts = [h["text"] for h in article_data.get("headings", []) if h.get("text")]
            
            rewrite_result = model.rewrite_article(original_text, heading_texts=heading_texts)
            
            # Handle backward compatibility: Gemma returns 4 items, other models return 3
            if len(rewrite_result) == 4:
                generated_title, generated_article, time_taken, story_highlights = rewrite_result
            else:
                generated_title, generated_article, time_taken = rewrite_result
                story_highlights = None
                
        except Exception as e:
            run_stats["rewrite_failures"] += 1
            logger.error(f"Rewrite failed: {e}")
            continue
        
        # Save Output txt file for debugging
        file_name = f"rewritten_{REWRITER_MODE.lower()}_0.txt"
        output_path = os.path.join(RESULTS_DIR, file_name)
        
        full_output = f"ORIGINAL TITLE: {original_title}\n\n"
        full_output += f"ORIGINAL ARTICLE:\n{original_text}\n\n"
        full_output += f"GENERATED TITLE:\n{generated_title}\n\n"
        full_output += f"REWRITTEN ARTICLE:\n{generated_article}\n\n"
        full_output += f"--- METADATA ---\n"
        full_output += f"Source: {article['source_name']}\n"
        full_output += f"URL: {article_url}\n"
        full_output += f"Model: {MODEL_NAME}\n"
        full_output += f"Mode: {REWRITER_MODE}\n"
        full_output += f"Time Taken: {time_taken:.2f}s\n"

        save_output(output_path, full_output)

        # Generate Mock Summary and Length Metrics
        original_length = len(original_text)
        rewritten_length = len(generated_article)
        
        # Determine summary highlights (use provided from Gemma, or generate fallback)
        if story_highlights and len(story_highlights) > 0:
            summary = story_highlights
        else:
            summary = [s.strip() for s in generated_article.split('.')[:3] if len(s.strip()) > 10]
            if not summary:
                summary = ["No summary available."]
        

        
        headings = article_data.get("headings", [])
        tables = article_data.get("tables", [])
        original_paragraphs_count = article_data.get("original_paragraphs_count", 1)
        
        run_stats["headings_extracted"] += len(headings)
        run_stats["tables_extracted"] += len(tables)
        run_stats["summary_points_generated"] += len(summary)
        
        logger.info(f"Article Metrics -> Headings: {len(headings)} | Tables: {len(tables)} | Summary Points: {len(summary)} | Orig Len: {original_length} | Rewritten Len: {rewritten_length}")

        # Classify the rewritten article using TF-IDF + Naive Bayes
        category, category_confidence = predict_category(generated_title, generated_article)
        logger.info(f"Classification -> Category: {category} | Confidence: {category_confidence:.4f}")

        # Build Document for MongoDB
        image_url = article_data.get("image_url", "")
        article_dt = parse_publish_date(article["publish_date"])
        published_iso = article_dt.astimezone(timezone.utc).isoformat() if article_dt else datetime.now(timezone.utc).isoformat()
        
        document = {
            "source": article["source_name"],
            "feed_url": article["feed_url"],
            "original_url": article_url,
            "original_title": original_title,
            "author": author,
            "published_date": article["publish_date"],
            "published_iso": published_iso,
            "image_url": image_url,
            "original_article": original_text,
            "rewritten_title": generated_title,
            "rewritten_article": generated_article,
            "rewrite_model": MODEL_NAME,
            "status": "processed",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "headings": headings,
            "tables": tables,
            "summary": summary,
            "original_length": original_length,
            "rewritten_length": rewritten_length,
            "original_paragraphs_count": original_paragraphs_count,
            "category": category,
            "category_confidence": category_confidence
        }
        
        if story_highlights:
            document["story_highlights"] = story_highlights
        
        if save_article(document):
            run_stats["mongodb_inserted"] += 1
            if image_url:
                logger.info("Image stored in MongoDB")
        else:
            run_stats["mongodb_existing"] += 1



    # Update pipeline state timestamp
    update_last_successful_run(datetime.now(timezone.utc))
        
    logger.info("Pipeline completed successfully.")
    print_summary(run_stats, pipeline_start_time)

def print_summary(stats, start_time):
    duration = time.time() - start_time
    summary = f"""
==================================================
PIPELINE RUN SUMMARY
====================

Feeds checked:            {stats['feeds_checked']}

Articles fetched:         {stats['articles_fetched']}

Articles skipped:
  Duplicate:              {stats['articles_skipped_duplicate']}
  Old:                    {stats['articles_skipped_old']}

Articles processed:       {stats['articles_processed']}

MongoDB:
  Inserted:               {stats['mongodb_inserted']}
  Already Exists:         {stats['mongodb_existing']}

Failures:
  Extraction:             {stats['extraction_failures']}
  Rewrite:                {stats['rewrite_failures']}

Structure Metrics:
  Headings Extracted:     {stats['headings_extracted']}
  Tables Extracted:       {stats['tables_extracted']}
  Summary Pts Generated:  {stats['summary_points_generated']}

Run Duration:             {duration:.2f} seconds

==================================================
"""
    print(summary)

if __name__ == "__main__":
    run_pipeline()
