import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://aihorde.net/api/v2"

API_KEY = (
    os.getenv("AI_HORDE_API_KEY")
    or "0000000000"
)

headers = {
    "apikey": API_KEY,
    "Client-Agent": "Youtube-Creator-Studio:1.0",
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/140.0.0.0 Safari/537.36"
    ),
}

payload = {
    "prompt": (
        "A cute small green cartoon dinosaur named Toby, "
        "friendly face, big expressive eyes, bright orange backpack, "
        "polished 2D children's animation style, "
        "full body, vertical composition"
    ),
    "params": {
        "width": 512,
        "height": 896,
        "steps": 20,
        "cfg_scale": 6.5,
        "sampler_name": "k_euler_a",
        "scheduler": "karras",
        "n_iter": 1,
        "use_nsfw_censor": True,
    },
    "models": [
        "AlbedoBase XL (SDXL)"
    ],
    "nsfw": False,
    "slow_workers": True,
    "extra_slow_workers": False,
    "trusted_workers": False,
    "validated_backends": True,
    "shared": False,
}

print("Testing AI Horde...")
print("URL:", API_URL)
print("Model:", payload["models"][0])
print("Size: 512x896")
print()

try:
    response = requests.post(
        f"{API_URL}/generate/async",
        headers=headers,
        json=payload,
        timeout=90,
    )

    print("HTTP:", response.status_code)
    print(response.text[:5000])

except Exception as exc:
    print()
    print("REQUEST FAILED")
    print(type(exc).__name__)
    print(exc)