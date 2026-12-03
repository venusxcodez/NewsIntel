import re
import time
import requests
from typing import Tuple
from src.models.base_model import BaseRewriter
from src.config import ARTICLE_TIMEOUT_SECONDS
from src.logger import logger


# Junk patterns to strip from the raw scraped text BEFORE sending to the LLM.
# These are navigation elements, UI chrome, and promotional footers that
# newspaper3k fails to filter from sites like IGN and PCGamer.
JUNK_PATTERNS = [
    # IGN navigation / UI chrome
    r"(?m)^News$",
    r"(?m)^Reviews$",
    r"(?m)^Discover$",
    r"(?m)^Videos$",
    r"(?m)^Account$",
    r"(?m)^IGN Logo.*$",
    r"(?m)^In This Article.*$",
    r"(?m)^ADVERTISEMENT.*$",
    r"(?m)^Related Reads.*$",
    r"(?m)^More Like This.*$",
    r"(?m)^Screenshot galleries?.*$",
    r"(?m)^Video controls?.*$",
    r"(?m)^See Results.*$",
    r"(?m)^Answer.*$",
    # "View N Images" gallery callouts
    r"(?m)^.*View \d+ Images?.*$",
    # Author bios: "X is Y's ... Editor. You can reach ... @..."
    r"(?m)^.*is [\w']+'s .*Editor\..*$",
    r"(?m)^.*You can reach .* at .*@.*$",
    r"(?m)^.*find (?:them|him|her) on (?:Bluesky|Twitter|X|Mastodon).*$",
    # Social / promo footers
    r"(?m)^.*(?:follow us|subscribe|join our|for more .* news).*$",
    r"(?m)^.*(?:WhatsApp|Telegram|Discord|Instagram|Google News).*$",
    # "What's your favorite..." engagement bait
    r"(?m)^What's your favo(?:u)?rite .*\?$",
    # Image captions / credits
    r"(?m)^.*\(Image via .*\).*$",
    r"(?m)^.*\(Image credit:? .*\).*$",
    r"(?m)^.*\(Screenshot:? .*\).*$",
    r"(?m)^.*\(Photo:? .*\).*$",
    # IGN Recommends badge
    r"(?m)^IGN\s*Logo\s*Recommends.*$",
    r"(?m)^Recommends.*$",
]

COMPILED_JUNK = [re.compile(p, re.IGNORECASE) for p in JUNK_PATTERNS]


def clean_input_text(text: str, heading_texts: list = None) -> str:
    """Remove known junk lines and heading text from scraped article before sending to LLM.
    
    Headings are stripped because they are rendered separately by the frontend.
    If the LLM sees them, it rewrites them as body text, causing duplication.
    """
    # Build a set of heading texts to strip (normalized for comparison)
    heading_set = set()
    if heading_texts:
        for h in heading_texts:
            heading_set.add(h.strip().lower())
    
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            cleaned.append(line)
            continue
        # Skip lines that exactly match a heading
        if stripped.lower() in heading_set:
            continue
        skip = False
        for pat in COMPILED_JUNK:
            if pat.fullmatch(stripped) or pat.search(stripped):
                skip = True
                break
        if not skip:
            cleaned.append(line)

    # Collapse runs of 3+ blank lines down to 2
    result = re.sub(r"\n{3,}", "\n\n", "\n".join(cleaned))
    return result.strip()


def clean_output_text(text: str) -> str:
    """Strip LLM self-referential commentary and leftover junk from generated article."""
    # Remove self-referential meta-commentary the LLM sometimes appends
    meta_patterns = [
        r"(?i)The original article was rewritten.*$",
        r"(?i)This article has been rewritten.*$",
        r"(?i)No markdown or promotional text was included.*$",
        r"(?i)The article adheres to professional journalism.*$",
        r"(?i)Note:.*rewritten.*requirements.*$",
        r"(?i)I have rewritten.*$",
        r"(?i)Here is the rewritten.*$",
        # Echoed prompt instructions
        r"(?i)^\s*Collapse duplicate paragraphs.*$",
        r"(?i)^\s*Normalize whitespace.*$",
        r"(?i)^\s*Remove duplicate headings.*$",
        r"(?i)^\s*Return clean article text.*$",
        r"(?i)^\s*Remove the following elements.*$",
    ]

    lines = text.split("\n")
    cleaned = []
    for line in lines:
        stripped = line.strip()
        skip = False
        for pat_str in meta_patterns:
            if re.search(pat_str, stripped):
                skip = True
                break
        # Also strip any leftover junk patterns
        if not skip:
            for pat in COMPILED_JUNK:
                if pat.fullmatch(stripped) or pat.search(stripped):
                    skip = True
                    break
        if not skip:
            cleaned.append(line)

    result = re.sub(r"\n{3,}", "\n\n", "\n".join(cleaned))
    # Strip markdown bold
    result = result.replace("**", "")
    return result.strip()


class OllamaQwenModel(BaseRewriter):
    def __init__(self, model_name: str = "qwen3:1.7b"):
        # The user specifically requested "qwen3:1.7b"
        super().__init__(model_name)
        self.api_url = "http://localhost:11434/api/generate"
        logger.info(f"Initializing Ollama Model: {self.model_name}")

    def generate_title(self, original_text: str) -> str:
        # Title is generated along with the article in rewrite_article
        return ""

    def rewrite_article(self, original_text: str, heading_texts: list = None) -> Tuple[str, str, float]:
        start_time = time.time()
        logger.info("Ollama request started for article rewriting...")

        # --- Pre-process: strip navigation/UI junk AND heading text before it reaches the LLM ---
        cleaned_input = clean_input_text(original_text, heading_texts=heading_texts)
        logger.info(f"Input cleaning: {len(original_text)} -> {len(cleaned_input)} chars")

        prompt = f"""You are a senior esports journalist.

Here is the original article you need to rewrite:
{cleaned_input}

---

Rewrite the article for publication on a gaming news website.

Requirements:
* Generate a completely new SEO-friendly title.
* Rewrite the FULL article.
* Preserve all facts, names, dates, statistics, and esports terminology.
* Do not invent information.
* You MUST NOT summarize or condense the article.
* You MUST rewrite the article paragraph by paragraph, preserving the EXACT paragraph structure.
* Preserve ALL bullet points exactly as they appear (using `-` or `*`).
* Preserve ALL numerical values, statistics, patch notes, and specific details.
* DO NOT rewrite, explain, or include raw table data. Tables will be rendered separately.
* Maintain professional journalism style.
* EXCLUDE promotional text, social media links, "follow us", "subscribe", or "brought to you by" messages.
* EXCLUDE "Related Articles", "Related Reads", "Read More", or "More Like This" sections.
* EXCLUDE author biographies, email addresses, social media handles, and contact information.
* EXCLUDE engagement bait questions like "What's your favorite...?"
* EXCLUDE image gallery callouts like "View N Images".
* EXCLUDE image captions and credits like "(Image via HoYoverse)" or "(Image credit: Supercell)".
* EXCLUDE site navigation labels (News, Reviews, Discover, Videos, Account, IGN Logo, In This Article).
* Do NOT wrap the title in asterisks or markdown.
* Do NOT use markdown headings like `#`, `##`, or `###` in the article body.
* Do NOT add any commentary, notes, or explanation about the rewriting process.
* Output ONLY the rewritten title and article text, nothing else.

Return output ONLY in this format (nothing else before or after):

TITLE:
...

ARTICLE:
...
"""
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,  # low hallucination, deterministic output
                "top_p": 0.9,
                "top_k": 40
            }
        }

        try:
            # Setting a high timeout because rewriting takes time.
            response = requests.post(self.api_url, json=payload, timeout=ARTICLE_TIMEOUT_SECONDS)
            response.raise_for_status()

            result = response.json()
            generated_text = result.get("response", "")
            inference_time = time.time() - start_time

            logger.info(f"Ollama request completed. Inference time: {inference_time:.2f}s | Response length: {len(generated_text)} chars")

            # Robust output parsing
            title = ""
            article = ""

            if "TITLE:" in generated_text and "ARTICLE:" in generated_text:
                parts = generated_text.split("ARTICLE:", 1)
                title_part = parts[0]
                article_part = parts[1]

                title = title_part.replace("TITLE:", "").replace("**", "").strip()
                # --- Post-process: strip LLM commentary and leftover junk ---
                article = clean_output_text(article_part)
                logger.info("Parsing success: Extracted TITLE and ARTICLE.")
            else:
                logger.warning("Parsing failure: Malformed response from Ollama. Attempting fallback extraction.")
                # Fallback: Treat first line as title, rest as article
                lines = generated_text.strip().split('\n')
                if lines:
                    title = lines[0].replace("TITLE:", "").replace("**", "").strip()
                    article = clean_output_text("\n".join(lines[1:]).replace("ARTICLE:", ""))
                    if not article:
                        article = generated_text  # Safe fallback
                else:
                    title = "Failed to Generate Title"
                    article = generated_text

            return title, article, inference_time

        except requests.exceptions.Timeout:
            elapsed = time.time() - start_time
            logger.error(f"⏱️ TIMEOUT: Article rewrite exceeded {ARTICLE_TIMEOUT_SECONDS}s limit (ran for {elapsed:.0f}s). Skipping...")
            raise
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama request failed: {e}")
            raise e
        except Exception as e:
            logger.error(f"Unexpected error during Ollama inference: {e}")
            raise e
