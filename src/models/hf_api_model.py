import time
from typing import Tuple
from huggingface_hub import InferenceClient
from src.models.base_model import BaseRewriter
from src.logger import logger
from src.config import HF_TOKEN

class HFApiModel(BaseRewriter):
    def __init__(self, model_name: str):
        super().__init__(model_name)
        if not HF_TOKEN:
            raise ValueError("HF_TOKEN environment variable is not set. Cannot use HFApiModel.")
        
        logger.info(f"Initializing API Model: {self.model_name}")
        self.client = InferenceClient(model=self.model_name, token=HF_TOKEN)
        
        self.instruction_prompt = """You are a senior esports news editor for 16Score.

Rewrite this article for publication.

Requirements:
- Create a completely new title.
- Preserve all facts.
- Preserve all names.
- Preserve all events.
- Preserve all dates.
- Preserve all statistics.
- Do not add information.
- Do not remove important information.
- Use a professional esports journalism tone.
- Keep important SEO keywords naturally.

IMPORTANT:
- Rewrite the COMPLETE article from beginning to end.
- Do not summarize, shorten, truncate, or omit any section.
- Preserve the overall article length as closely as possible while rewriting.

Return:

TITLE:
<new title>

ARTICLE:
<rewritten article>

Original Article:
{text}
"""

    def generate_title(self, original_text: str) -> str:
        # Title is generated concurrently in rewrite_article
        return "Generated within rewrite_article"

    def rewrite_article(self, original_text: str) -> Tuple[str, str, float]:
        """
        Rewrites the article and returns (title, article, response_time).
        """
        prompt = self.instruction_prompt.format(text=original_text)
        messages = [{"role": "user", "content": prompt}]
        
        logger.info("Sending request to HuggingFace API...")
        start_time = time.time()
        
        try:
            response = self.client.chat_completion(
                messages=messages,
                max_tokens=1500,
                temperature=0.7
            )
            
            elapsed_time = time.time() - start_time
            output_text = response.choices[0].message.content
            
            title, article = self._parse_generated_output(output_text)
            return title, article, elapsed_time
            
        except Exception as exc:
            logger.error(f"API Request failed: {exc}")
            return "Error parsing title", "Error generating article", time.time() - start_time

    def _parse_generated_output(self, output_text: str) -> Tuple[str, str]:
        title = "Could not parse title"
        article = output_text
        
        if "TITLE:" in output_text and "ARTICLE:" in output_text:
            try:
                parts = output_text.split("ARTICLE:")
                title_part = parts[0].split("TITLE:")[1].strip()
                article_part = parts[1].strip()
                title = title_part
                article = article_part
            except Exception:
                pass
        return title, article
