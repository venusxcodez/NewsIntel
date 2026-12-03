import os
import time
import traceback
from huggingface_hub import InferenceClient

HF_TOKEN = os.environ.get("HF_TOKEN", "")
MODEL = "Qwen/Qwen3-1.7B"

TEST_PROMPT = "Rewrite this headline professionally:\n\nPUBG Mobile x Naruto collaboration is coming soon"

def main():
    print(f"\nConnecting to Hugging Face Inference API...")
    print(f"Model: {MODEL}")
    print(f"Token loaded: {'Yes' if HF_TOKEN else 'NO — set HF_TOKEN env variable!'}\n")

    try:
        client = InferenceClient(token=HF_TOKEN)

        start_time = time.time()

        response = client.chat_completion(
            model=MODEL,
            messages=[{"role": "user", "content": TEST_PROMPT}],
            max_tokens=256,
        )

        elapsed = time.time() - start_time

        generated_text = response.choices[0].message.content

        print(f"""
==================================================
QWEN API TEST
=============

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
QWEN API TEST — FAILED
======================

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
