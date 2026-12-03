from abc import ABC, abstractmethod

class BaseRewriter(ABC):
    """
    Abstract base class for all rewriting models.
    """
    def __init__(self, model_name: str):
        self.model_name = model_name

    @abstractmethod
    def generate_title(self, original_text: str) -> str:
        """Generates a new SEO friendly title for the article."""
        pass

    @abstractmethod
    def rewrite_article(self, original_text: str, heading_texts: list = None) -> str:
        """Rewrites the body of the article."""
        pass


