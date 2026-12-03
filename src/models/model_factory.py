from src.models.base_model import BaseRewriter
from src.models.hf_api_model import HFApiModel
from src.models.local_t5_model import LocalT5Model
from src.models.mock_model import MockRewriter
from src.models.ollama_qwen_model import OllamaQwenModel
from src.models.ollama_gemma_model import OllamaGemmaModel
from src.logger import logger

def get_model(rewriter_mode: str, model_name: str) -> BaseRewriter:
    """
    Factory function to instantiate the correct model wrapper.
    """
    logger.info(f"Instantiating model factory for mode: {rewriter_mode}, model: {model_name}")
    
    if rewriter_mode.lower() == "hf_api":
        return HFApiModel(model_name)
    elif rewriter_mode.lower() == "local":
        return LocalT5Model(model_name)
    elif rewriter_mode.lower() == "mock":
        return MockRewriter(model_name)
    elif rewriter_mode.lower() == "ollama_qwen":
        return OllamaQwenModel(model_name)
    elif rewriter_mode.lower() == "ollama_gemma":
        return OllamaGemmaModel(model_name)
    else:
        raise ValueError(f"Unknown rewriter mode: {rewriter_mode}")
