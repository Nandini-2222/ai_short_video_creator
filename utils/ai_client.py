
"""
Local AI client for Ollama.

Provides separate generation helpers for:
- Normal agents
- Trending agent
- Research agent
- Story Planner agent
- Educational Content Generator

Supports:
- Configurable request timeout
- Native JSON generation
- JSON schema-constrained generation
- Existing agent compatibility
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

# Default timeout for existing agents.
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
    timeout=REQUEST_TIMEOUT,
    response_format=None,
):
    """
    Generate text using a local Ollama model.

    Parameters
    ----------
    prompt:
        Input prompt for the model.

    retries:
        Number of generation attempts.

    num_predict:
        Maximum number of output tokens.

    temperature:
        Controls generation randomness.

    model:
        Ollama model name.

    num_ctx:
        Model context size.

    timeout:
        HTTP request timeout in seconds.

    response_format:
        None for normal text generation.
        "json" for native JSON generation.
        Dictionary for JSON schema-constrained generation.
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
                f"[AI CLIENT] Timeout: "
                f"{timeout} seconds"
            )

            print(
                f"[AI CLIENT] Attempt "
                f"{attempt + 1}/{retries}"
            )

            # ==========================================
            # BUILD OLLAMA REQUEST PAYLOAD
            # ==========================================

            payload = {
                "model": selected_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": num_predict,
                    "num_ctx": num_ctx,
                },
            }

            # Enable structured output only when requested.
            # Existing agents continue using normal text.

            if response_format is not None:

                payload["format"] = response_format

                if isinstance(response_format, dict):

                    print(
                        "[AI CLIENT] Response format: "
                        "JSON Schema"
                    )

                else:

                    print(
                        f"[AI CLIENT] Response format: "
                        f"{response_format}"
                    )

            # ==========================================
            # SEND REQUEST TO OLLAMA
            # ==========================================

            response = requests.post(
                OLLAMA_URL,
                json=payload,
                timeout=timeout,
            )

            response.raise_for_status()

            data = response.json()

            # STRUCTURED_RESPONSE_DIAGNOSTICS_V1

            if response_format is not None:

                done_reason = data.get(
                    "done_reason", "unknown"
                )

                print(
                    "[AI CLIENT] Completion reason:",
                    done_reason,
                )

                print(
                    "[AI CLIENT] Input tokens:",
                    data.get("prompt_eval_count"),
                )

                print(
                    "[AI CLIENT] Output tokens:",
                    data.get("eval_count"),
                )

                if done_reason == "length":

                    print(
                        "[AI CLIENT] WARNING: "
                        "Structured response reached "
                        "its generation limit."
                    )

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

        # ==============================================
        # TIMEOUT ERROR
        # ==============================================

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

        # ==============================================
        # CONNECTION ERROR
        # ==============================================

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

        # ==============================================
        # HTTP ERROR
        # ==============================================

        except requests.exceptions.HTTPError as e:

            last_error = e

            print(
                "[AI CLIENT] "
                f"Ollama HTTP error: {e}"
            )

        # ==============================================
        # GENERAL ERROR
        # ==============================================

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
    - Smaller output
    - Smaller context

    This is important for CPU-only systems where
    larger generations can take several minutes.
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
