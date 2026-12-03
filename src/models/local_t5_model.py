import time
from typing import Tuple
from src.models.base_model import BaseRewriter
from src.logger import logger

try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

class LocalT5Model(BaseRewriter):
    def __init__(self, model_name: str):
        super().__init__(model_name)
        if not TRANSFORMERS_AVAILABLE:
            raise ImportError("transformers and torch are required for LocalT5Model")
            
        logger.info(f"Loading local model: {self.model_name}")
        
        # Determine device
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Using device: {self.device}")
        
        start_time = time.time()
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_name).to(self.device)
        logger.info(f"Model loaded in {time.time() - start_time:.2f} seconds")

    def generate_title(self, original_text: str) -> str:
        prompt = f"Generate an SEO friendly title for this article: {original_text[:500]}"
        return self._generate(prompt)

    def rewrite_article(self, original_text: str) -> Tuple[str, str, float]:
        start_time = time.time()
        
        logger.info("Generating article rewrite...")
        
        paragraphs = [p.strip() for p in original_text.split('\n') if p.strip()]
        rewritten_paragraphs = []
        
        for i, p in enumerate(paragraphs):
            if len(p) < 30:
                rewritten_paragraphs.append(p)
                continue
                
            prompt = f"Paraphrase: {p}"
            logger.info(f"Rewriting paragraph {i+1}/{len(paragraphs)}...")
            rewritten_p = self._generate(prompt)
            rewritten_paragraphs.append(rewritten_p)
            
        article = "\n\n".join(rewritten_paragraphs)
        
        logger.info("Generating new title...")
        title = self.generate_title(article)
        
        return title, article, time.time() - start_time

    def _generate(self, text: str) -> str:
        inputs = self.tokenizer(text, return_tensors="pt", max_length=1024, truncation=True).to(self.device)
        outputs = self.model.generate(**inputs, max_new_tokens=1024, num_beams=4)
        return self.tokenizer.decode(outputs[0], skip_special_tokens=True)
