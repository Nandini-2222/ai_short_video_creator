import requests

from utils.config import (
    LOCAL_MODEL,
    OLLAMA_URL,
)


def test_local_model():

    print("=" * 60)
    print("QWEN MODEL AVAILABILITY TEST")
    print("=" * 60)

    print(
        f"Configured model: {LOCAL_MODEL}"
    )

    print(
        f"Ollama endpoint: {OLLAMA_URL}"
    )

    # ======================================================
    # CHECK OLLAMA SERVER
    # ======================================================

    try:

        base_url = OLLAMA_URL.replace(
            "/api/generate",
            ""
        )

        response = requests.get(
            base_url,
            timeout=10
        )

        response.raise_for_status()

        print(
            "\nOllama server: RUNNING"
        )

    except Exception as e:

        print(
            "\nOllama server: NOT AVAILABLE"
        )

        print(
            f"Error: {e}"
        )

        return

    # ======================================================
    # CHECK MODEL
    # ======================================================

    try:

        response = requests.get(
            f"{base_url}/api/tags",
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        models = data.get(
            "models",
            []
        )

        model_names = [
            model.get("name", "")
            for model in models
        ]

        print("\nInstalled models:")

        if not model_names:

            print(
                "No local models found."
            )

        else:

            for name in model_names:

                print(
                    f"  - {name}"
                )

        # ==================================================
        # CHECK QWEN
        # ==================================================

        if LOCAL_MODEL in model_names:

            print(
                f"\nModel '{LOCAL_MODEL}': INSTALLED"
            )

        else:

            print(
                f"\nModel '{LOCAL_MODEL}': NOT FOUND"
            )

            print(
                f"Run: ollama pull {LOCAL_MODEL}"
            )

    except Exception as e:

        print(
            f"\nCould not check installed models: {e}"
        )


# ==========================================================
# RUN TEST
# ==========================================================

if __name__ == "__main__":

    test_local_model()