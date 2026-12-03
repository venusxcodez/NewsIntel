import os
import sys

# Ensure src is in path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.rss_reader import fetch_articles_from_feed
from src.article_extractor import extract_article
from src.models.ollama_qwen_model import OllamaQwenModel
from src.config import RSS_FEEDS

def run_test():
    print("==================================================")
    print("OLLAMA QWEN3:1.7B PIPELINE TEST")
    print("==================================================")

    # 1. Pull an article from the feed
    test_feed = RSS_FEEDS[0]
    print(f"Fetching from feed: {test_feed}")
    articles = fetch_articles_from_feed(test_feed)
    
    if not articles:
        print("No articles found in feed.")
        return

    first_article = articles[0]
    article_url = first_article["article_url"]
    print(f"Extracting article: {first_article['title']}")
    
    # 2. Extract article
    article_data = extract_article(article_url)
    if not article_data or not article_data["text"]:
        print("Failed to extract article text.")
        return

    original_text = article_data["text"]
    print(f"Extraction successful. Original length: {len(original_text)} chars")

    # 3. Send to Ollama
    print("\nInitializing Ollama model...")
    model = OllamaQwenModel("qwen3:1.7b")
    
    print("Sending request to Ollama (this may take a while)...")
    try:
        generated_title, generated_article, inference_time = model.rewrite_article(original_text)
        
        print("\n==================================================")
        print("TEST RESULTS")
        print("==================================================")
        print(f"Generated Title: {generated_title}")
        print(f"Article Length:  {len(generated_article)} characters")
        print(f"Inference Time:  {inference_time:.2f} seconds")
        print("==================================================")
        
        # Optional: Print a snippet of the generated article to verify
        print("\nSnippet of Generated Article:")
        print(generated_article[:500] + "...\n")
        
    except Exception as e:
        print(f"\nTEST FAILED: {e}")

if __name__ == "__main__":
    run_test()
