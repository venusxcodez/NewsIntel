import os
import time
import traceback
from dotenv import load_dotenv
from google import genai

# Load environment variables from .env
load_dotenv()

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL = "gemini-2.5-flash"

ARTICLE_SAMPLE = """PUBG Mobile has announced a collaboration with Naruto Shippuden that will arrive in the upcoming 4.5 version update. Players can expect themed events, exclusive rewards, outfit sets, and character voice packs inspired by the anime series."""

SYSTEM_PROMPT = """You are a senior esports journalist.

Rewrite the article for publication on a gaming news website.

Requirements:
* Generate a completely new SEO-friendly title.
* Rewrite the entire article.
* Preserve all facts.
* Preserve all names.
* Preserve all dates and version numbers.
* Preserve all important information.
* Use professional esports journalism tone.
* Do not invent information.

Return exactly:
TITLE:
...

ARTICLE:
..."""

def main():
    print(f"\nConnecting to Google GenAI API...")
    print(f"Model: {MODEL}")
    print(f"API Key loaded: {'Yes' if GEMINI_API_KEY else 'NO — set GEMINI_API_KEY in .env!'}\n")

    if not GEMINI_API_KEY:
        print("Error: No API key found. Exiting.")
        return

    try:
        # Initialize the GenAI client
        client = genai.Client(api_key=GEMINI_API_KEY)

        # Combine the prompt and the article
        prompt = f"{SYSTEM_PROMPT}\n\nORIGINAL ARTICLE:\n{ARTICLE_SAMPLE}"

        start_time = time.time()

        # Send the request
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
        )

        elapsed = time.time() - start_time
        generated_text = response.text
        output_length = len(generated_text)

        print(f"""
==================================================
GEMINI TEST
===========

Model:
{MODEL}

Response Time:
{elapsed:.2f} seconds

Generated Output:

{generated_text}

==================================================""")

    except Exception as e:
        elapsed = time.time() - start_time if 'start_time' in dir() else 0

        print(f"""
==================================================
GEMINI TEST — FAILED
====================

Model:
{MODEL}

Exception Type:
{type(e).__name__}

Exception Message:
{e}

Full Traceback:
{traceback.format_exc()}
==================================================""")

if __name__ == "__main__":
    main()
