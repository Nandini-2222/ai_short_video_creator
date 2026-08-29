import time

from google import genai
from utils.config import GEMINI_API_KEY

# ==========================================================
# GEMINI CLIENT
# ==========================================================

client = genai.Client(api_key=GEMINI_API_KEY)

# ==========================================================
# AVAILABLE MODELS (Priority Order)
# ==========================================================

MODELS = [
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-flash-latest",
]

# ==========================================================
# GENERATE CONTENT
# ==========================================================

def generate(prompt, retries=3):

    last_error = None

    for model in MODELS:

        for attempt in range(retries):

            try:

                response = client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                if response and response.text:
                    return response.text.strip()

                raise Exception("Empty response received.")

            except Exception as e:

                last_error = e

                print(
                    f"[Gemini] Model: {model} | "
                    f"Attempt: {attempt + 1}/{retries} | "
                    f"Error: {e}"
                )

                time.sleep(2)

        print(f"❌ Switching to next model...\n")

    raise Exception(
        f"All Gemini models failed.\n\nLast Error:\n{last_error}"
    )