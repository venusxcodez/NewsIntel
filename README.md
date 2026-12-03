# NewsIntel: AI-Driven News Extraction and Processing System

NewsIntel is a standalone AI project that autonomously discovers, extracts, rewrites, and serves esports and gaming news.

## Architecture

The system operates entirely independently through a linear pipeline:

1. **RSS Ingestion**: Periodically checks configured RSS feeds for new articles.
2. **Article Extraction**: Scrapes the full article text, authors, dates, structure (headings and tables), and featured images.
3. **AI Rewriting**: Uses local (Ollama Qwen/Gemma) or API-based LLMs to rewrite the article entirely, preserving factual accuracy while producing an SEO-friendly, unique piece of journalism.
4. **MongoDB Storage**: Stores the final processed article along with all extracted metadata and summary highlights.
5. **Flask API**: Serves the stored articles to the frontend.
6. **React Frontend**: A Vite-based web interface to display the articles beautifully, preserving their original structure and tables.

## Components

- `main.py`: The entry point that starts the scheduler.
- `src/pipeline.py`: The core ingestion and AI processing logic.
- `src/api/app.py`: The Flask API backend.
- `frontend/`: The React web frontend.