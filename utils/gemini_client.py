import time
import requests

# ==========================================================
# LOCAL AI CONFIGURATION
# ==========================================================

OLLAMA_URL = "http://localhost:11434/api/generate"

# Local open-source model
MODEL = "qwen3:8b"

# ==========================================================
# GENERATE CONTENT
# ==========================================================

def generate(prompt, retries=3):

    last_error = None

    for attempt in range(retries):

        try:

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL,
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=300,
            )

            response.raise_for_status()

            data = response.json()

            text = data.get("response", "")

            if text:

                return text.strip()

            raise Exception(
                "Empty response received from local model."
            )

        except Exception as e:

            last_error = e

            print(
                f"[Local AI] "
                f"Model: {MODEL} | "
                f"Attempt: {attempt + 1}/{retries} | "
                f"Error: {e}"
            )

            time.sleep(2)

    raise Exception(
        f"Local AI model failed after {retries} attempts.\n\n"
        f"Model: {MODEL}\n"
        f"Last Error:\n{last_error}"
    )