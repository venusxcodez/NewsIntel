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

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_gemma_pipeline():
    url = "https://gamingonphone.com/news/gigabash-is-coming-soon-to-mobile-with-its-acclaimed-kaiju-action/"
    
    # 1. Extract
    print(f"Extracting article from {url}...")
    article_data = extract_article(url)
    if not article_data:
        print("Extraction failed!")
        return
        
    print(f"\n[ORIGINAL TITLE]: {article_data['title']}")
    print(f"[ORIGINAL LENGTH]: {len(article_data['text'])} characters")
    
    heading_texts = [h["text"] for h in article_data.get("headings", []) if h.get("text")]
    
    # 2. Rewrite
    print("\nInitializing Gemma Model (gemma3:4b)...")
    model = OllamaGemmaModel("gemma3:4b")
    
    print("Rewriting article (this may take a few minutes depending on your hardware)...")
    try:
        new_title, new_article, time_taken = model.rewrite_article(article_data['text'], heading_texts=heading_texts)
        
        print("\n" + "="*50)
        print("REWRITE COMPLETE")
        print("="*50)
        print(f"Time Taken: {time_taken:.2f} seconds")
        print(f"Original Length: {len(article_data['text'])}")
        print(f"New Length: {len(new_article)}")
        print(f"\n[NEW TITLE]:\n{new_title}")
        print(f"\n[NEW ARTICLE]:\n{new_article[:500]}...\n(truncated for console)")
        
        # Save to file to view full output
        output_file = "results/gemma_test_output.txt"
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"TITLE:\n{new_title}\n\nARTICLE:\n{new_article}")
        print(f"\nFull rewrite saved to {output_file}")
        
    except Exception as e:
        print(f"Rewrite failed: {e}")

if __name__ == "__main__":
    test_gemma_pipeline()
