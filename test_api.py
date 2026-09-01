import requests

from utils.config import (
    LOCAL_MODEL,
    OLLAMA_URL,
)


print("=" * 60)
print("LOCAL MODEL TEST")
print("=" * 60)

print(f"Model: {LOCAL_MODEL}")
print(f"Ollama URL: {OLLAMA_URL}")

try:

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": LOCAL_MODEL,
            "prompt": (
                "Give me 5 YouTube technology topic ideas. "
                "Return only a numbered list."
            ),
            "stream": False,
        },
        timeout=120,
    )

    response.raise_for_status()

    data = response.json()

    result = data.get(
        "response",
        ""
    )

    if result and result.strip():

        print("\nQwen response:\n")
        print(result.strip())

        print("\n" + "=" * 60)
        print("LOCAL MODEL TEST SUCCESSFUL")
        print("=" * 60)

    else:

        print(
            "\nERROR: Ollama returned an empty response."
        )

except requests.exceptions.ConnectionError:

    print(
        "\nERROR: Could not connect to Ollama."
    )

    print(
        "Make sure Ollama is running."
    )

    print(
        "Try: ollama run qwen2.5:7b"
    )

except requests.exceptions.Timeout:

    print(
        "\nERROR: Ollama request timed out."
    )

except Exception as e:

    print(
        f"\nERROR: {e}"
    )