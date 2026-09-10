"""
Local AI client for Ollama.

Provides separate generation helpers for:
- Normal agents
- Trending agent
- Research agent
- Story Planner agent
"""

import time

import requests

from utils.config import (
    LOCAL_MODEL,
    OLLAMA_URL,
)


# ==========================================================
# MODEL SETTINGS
# ==========================================================

# Keep the timeout reasonable so the UI does not appear frozen.
REQUEST_TIMEOUT = 60

DEFAULT_RETRIES = 1


# Normal agents
DEFAULT_NUM_PREDICT = 1200


# Trending
TRENDING_MODEL = "qwen2.5:3b"
TRENDING_NUM_PREDICT = 220


# Research
RESEARCH_MODEL = "qwen2.5:3b"
RESEARCH_NUM_PREDICT = 900


# Story Planner
#
# Story Planner does not need a huge response.
# Keeping this smaller makes Qwen considerably faster on CPU.
STORY_MODEL = "qwen2.5:3b"
STORY_NUM_PREDICT = 500


# ==========================================================
# LOCAL OLLAMA GENERATION
# ==========================================================

def generate_local(
    prompt,
    retries=DEFAULT_RETRIES,
    num_predict=DEFAULT_NUM_PREDICT,
    temperature=0.3,
    model=None,
    num_ctx=4096,
):
    """
    Generate text using a local Ollama model.
    """

    if not prompt or not str(prompt).strip():
        raise ValueError(
            "AI prompt cannot be empty."
        )

    selected_model = model or LOCAL_MODEL

    last_error = None

    for attempt in range(retries):
        start_time = time.time()

        try:
            print(
                f"[AI CLIENT] Model: "
                f"{selected_model}"
            )

            print(
                f"[AI CLIENT] Prompt size: "
                f"{len(prompt):,} characters"
            )

            print(
                f"[AI CLIENT] Max output tokens: "
                f"{num_predict}"
            )

            print(
                f"[AI CLIENT] Context size: "
                f"{num_ctx}"
            )

            print(
                f"[AI CLIENT] Attempt "
                f"{attempt + 1}/{retries}"
            )

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": selected_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": num_predict,
                        "num_ctx": num_ctx,
                    },
                },
                timeout=REQUEST_TIMEOUT,
            )

            response.raise_for_status()

            data = response.json()

            text = data.get(
                "response",
                "",
            )

            elapsed = time.time() - start_time

            print(
                f"[AI CLIENT] Generation completed "
                f"in {elapsed:.2f} seconds"
            )

            if not text or not text.strip():
                raise Exception(
                    "Local model returned "
                    "an empty response."
                )

            print(
                "[AI CLIENT] "
                "Local model generation successful."
            )

            return text.strip()

        except requests.exceptions.Timeout as e:

            last_error = e

            elapsed = time.time() - start_time

            print(
                f"[AI CLIENT] Request timed out "
                f"after {elapsed:.2f} seconds."
            )

            print(
                f"[AI CLIENT] Attempt "
                f"{attempt + 1}/{retries} failed."
            )

        except requests.exceptions.ConnectionError as e:

            last_error = e

            print(
                "[AI CLIENT] "
                "Could not connect to Ollama."
            )

            print(
                "[AI CLIENT] "
                "Make sure Ollama is running."
            )

        except requests.exceptions.HTTPError as e:

            last_error = e

            print(
                "[AI CLIENT] "
                f"Ollama HTTP error: {e}"
            )

        except Exception as e:

            last_error = e

            print(
                "[AI CLIENT] "
                f"Generation error: {e}"
            )

        # Retry only if another attempt is configured.
        if attempt < retries - 1:

            print(
                "[AI CLIENT] "
                "Retrying local model..."
            )

            time.sleep(2)

    raise Exception(
        "Local model generation failed.\n\n"
        f"Model: {selected_model}\n"
        f"Last Error: {last_error}"
    )


# ==========================================================
# NORMAL AI GENERATION
# ==========================================================

def generate(
    prompt,
    retries=DEFAULT_RETRIES,
):
    """
    Normal local AI generation.
    """

    print(
        "\n"
        "[AI CLIENT] Starting local AI generation..."
    )

    return generate_local(
        prompt=prompt,
        retries=retries,
        num_predict=DEFAULT_NUM_PREDICT,
        temperature=0.3,
        model=LOCAL_MODEL,
        num_ctx=4096,
    )


# ==========================================================
# TRENDING AI GENERATION
# ==========================================================

def generate_trending(
    prompt,
    retries=DEFAULT_RETRIES,
):
    """
    AI generation used by the Trending agent.
    """

    print(
        "\n"
        "[AI CLIENT] Starting Trending AI generation..."
    )

    print(
        f"[AI CLIENT] Trending model: "
        f"{TRENDING_MODEL}"
    )

    return generate_local(
        prompt=prompt,
        retries=retries,
        num_predict=TRENDING_NUM_PREDICT,
        temperature=0.1,
        model=TRENDING_MODEL,
        num_ctx=4096,
    )


# ==========================================================
# RESEARCH AI GENERATION
# ==========================================================

def generate_research(
    prompt,
    retries=DEFAULT_RETRIES,
):
    """
    AI generation used by the Research agent.
    """

    print(
        "\n"
        "[AI CLIENT] Starting Research AI generation..."
    )

    print(
        f"[AI CLIENT] Research model: "
        f"{RESEARCH_MODEL}"
    )

    print(
        f"[AI CLIENT] Research output limit: "
        f"{RESEARCH_NUM_PREDICT} tokens"
    )

    return generate_local(
        prompt=prompt,
        retries=retries,
        num_predict=RESEARCH_NUM_PREDICT,
        temperature=0.2,
        model=RESEARCH_MODEL,
        num_ctx=4096,
    )


# ==========================================================
# STORY PLANNER AI GENERATION
# ==========================================================

def generate_story(
    prompt,
    retries=DEFAULT_RETRIES,
):
    """
    AI generation used by the Story Planner.

    Story Planner intentionally uses:
    - Qwen 2.5 3B
    - smaller output
    - smaller context

    This is important for CPU-only systems where
    a 900-token / 4096-context generation can take
    several minutes.
    """

    print(
        "\n"
        "[AI CLIENT] Starting Story Planner AI generation..."
    )

    print(
        f"[AI CLIENT] Story Planner model: "
        f"{STORY_MODEL}"
    )

    print(
        f"[AI CLIENT] Story Planner output limit: "
        f"{STORY_NUM_PREDICT} tokens"
    )

    return generate_local(
        prompt=prompt,
        retries=retries,
        num_predict=STORY_NUM_PREDICT,
        temperature=0.2,
        model=STORY_MODEL,
        num_ctx=2048,
    )