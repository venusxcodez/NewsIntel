import os
from dotenv import load_dotenv

# Load local .env
load_dotenv()

# We can fallback to the NewsIntel .env if needed during development
try:
    load_dotenv(r"d:\NewsIntel\.env")
except Exception:
    pass

# Choose rewriter mode: "mock", "local", "hf_api", or "ollama_qwen"
REWRITER_MODE = os.environ.get("REWRITER_MODE", "ollama_qwen").lower()

# Database Config
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB_NAME = os.environ.get("MONGO_DB_NAME", "NewsIntel")

# Scheduler Config
DEVELOPMENT_MODE = os.environ.get("DEVELOPMENT_MODE", "False").lower() in ("true", "1", "yes")
RUN_INTERVAL_MINUTES = int(os.environ.get("RUN_INTERVAL_MINUTES", "30"))
RUN_INTERVAL_SECONDS = int(os.environ.get("RUN_INTERVAL_SECONDS", "30"))

# Per-article timeout (seconds). If an article takes longer than this, skip it.
ARTICLE_TIMEOUT_SECONDS = int(os.environ.get("ARTICLE_TIMEOUT_SECONDS", "600"))

# Choose model names based on mode
LOCAL_MODEL_NAME = os.environ.get("LOCAL_MODEL_NAME", "humarin/chatgpt_paraphraser_on_T5_base")
API_MODEL_NAME = os.environ.get("API_MODEL_NAME", "Qwen/Qwen2.5-1.5B-Instruct")

# The active model name
if REWRITER_MODE == "local":
    MODEL_NAME = LOCAL_MODEL_NAME
elif REWRITER_MODE == "hf_api":
    MODEL_NAME = API_MODEL_NAME
elif REWRITER_MODE == "ollama_qwen":
    MODEL_NAME = os.environ.get("MODEL_NAME", "qwen3:1.7b")
elif REWRITER_MODE == "ollama_gemma":
    MODEL_NAME = os.environ.get("MODEL_NAME", "gemma3:4b")
else:
    MODEL_NAME = "mock_model"

# HuggingFace Token
HF_TOKEN = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACEHUB_API_TOKEN")

# RSS Feed Config
RSS_FEEDS = [
    "https://techcrunch.com/feed/",
    # "https://www.wired.com/feed/rss",
    "https://siliconangle.com/feed/",
    "https://finance.yahoo.com/news/rssindex",
    "https://www.theguardian.com/world/rss",
    "https://www.hindustantimes.com/feeds/rss/world-news/rssfeed.xml",
    "https://www.thehansindia.com/sports/feed",
    "https://www.insidesport.in/feed/",
    "https://www.etonline.com/news/rss",
    "https://www.tmz.com/rss.xml",
    "https://www.sciencedaily.com/rss/top/science.xml",
    "https://www.jpl.nasa.gov/feeds/news/"
]

# Directories
RESULTS_DIR = os.path.join(os.getcwd(), "results")
