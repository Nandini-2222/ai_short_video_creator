import os
import sys
import requests
from pathlib import Path
from urllib.parse import quote
from dotenv import load_dotenv

load_dotenv()

OUTPUT = Path("outputs/video/free_image_test.png")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

API_KEY = os.getenv("POLLINATIONS_API_KEY", "").strip()
MODEL = os.getenv("POLLINATIONS_IMAGE_MODEL", "flux")

PROMPT = """
A cute small green cartoon dinosaur named Toby, friendly round face,
big expressive eyes, short arms, bright orange backpack, happily
exploring a colorful prehistoric forest, polished 2D children's
animation style, storybook-quality environment, full body,
vertical composition, no text, no logo, no watermark
""".strip()

print("=" * 60)
print("POLLINATIONS IMAGE TEST")
print("=" * 60)
print("Model :", MODEL)
print("Output:", OUTPUT.resolve())
print()

if not API_KEY:
    print("ERROR: POLLINATIONS_API_KEY is not set.")
    print()
    print("Create a Pollinations API key, then set it in your .env:")
    print("POLLINATIONS_API_KEY=your_key_here")
    sys.exit(1)

url = (
    "https://gen.pollinations.ai/image/"
    + quote(PROMPT, safe="")
)

params = {
    "model": MODEL,
    "width": 512,
    "height": 768,
}

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Accept": "image/*",
    "User-Agent": "Youtube-Creator-Studio/1.0",
}

print("Generating ONE image...")
print("This does not modify video_agent.py.")
print()

try:
    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=180,
    )

    print("HTTP:", response.status_code)

    if not response.ok:
        print(response.text[:5000])
        sys.exit(1)

    content_type = response.headers.get("content-type", "")
    print("Content-Type:", content_type)
    print("Bytes:", len(response.content))

    if not response.content:
        print("ERROR: Empty image response.")
        sys.exit(1)

    OUTPUT.write_bytes(response.content)

    print()
    print("=" * 60)
    print("SUCCESS")
    print("=" * 60)
    print("Image:", OUTPUT.resolve())
    print()
    print("Open this image and check the dinosaur.")
    print("If it looks good, we can integrate Pollinations")
    print("into the full video pipeline.")

except requests.RequestException as exc:
    print()
    print("REQUEST FAILED")
    print(type(exc).__name__)
    print(exc)
    sys.exit(1)
