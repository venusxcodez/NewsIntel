import time
from typing import Tuple
from src.models.base_model import BaseRewriter
from src.logger import logger

class MockRewriter(BaseRewriter):
    def __init__(self, model_name: str = "mock_model"):
        super().__init__(model_name)
        logger.info("Initializing MOCK Model (No AI inference will be performed)")

    def generate_title(self, original_text: str) -> str:
        # Note: In the refactored pipeline, generate_title is generally called inside rewrite_article
        # or we just return both from rewrite_article.
        return "[MOCK TITLE] " + original_text[:50] + "..."

    def rewrite_article(self, original_text: str) -> Tuple[str, str, float]:
        start_time = time.time()
        
        logger.info("Generating fake article rewrite (Mock Mode)...")
        # Complete almost instantly
        time.sleep(0.1) 
        
        mock_title = "[MOCK TITLE] " + (original_text.split('\n')[0][:50] if original_text else "Fake Title")
        mock_article = "[MOCK ARTICLE]\n\n" + original_text
        
        return mock_title, mock_article, time.time() - start_time
