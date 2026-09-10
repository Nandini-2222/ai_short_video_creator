import os
import base64
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("POLLINATIONS_API_KEY")

IMAGE_PATH = (
    r"outputs\video\generated_scenes\character_images\scene_01.jpg"
)

OUTPUT_PATH = r"pollinations_i2v_test.mp4"

VIDEO_MODEL = "wan"

PROMPT = """
Animate the characters in the provided image.

The small green dinosaur actively runs forward.
His legs move continuously in a natural running cycle.
His short arms swing naturally while running.
His orange backpack bounces with his movement.
His head and body move naturally as he runs.

The environment also has subtle natural movement:
leaves and grass move gently in the breeze.

The camera follows the dinosaur smoothly.

Keep the exact character identity, face, body shape,
colors, clothing and accessories from the source image.

IMPORTANT:
Create continuous visible physical movement throughout
the entire video.
Do NOT make the character remain frozen.
Do NOT create a slideshow.
Do NOT only zoom or pan the original image.
The dinosaur itself must move.
"""

print("=" * 60)
print("POLLINATIONS IMAGE-TO-VIDEO TEST")
print("=" * 60)

if not API_KEY:
    raise RuntimeError("POLLINATIONS_API_KEY is missing from .env")

if not os.path.exists(IMAGE_PATH):
    raise RuntimeError(
        f"Scene image not found:\n{os.path.abspath(IMAGE_PATH)}"
    )

print("API KEY : SET")
print("Image   :", os.path.abspath(IMAGE_PATH))
print("Model   :", VIDEO_MODEL)
print("Output  :", os.path.abspath(OUTPUT_PATH))
print()
print("Reading source image...")

with open(IMAGE_PATH, "rb") as f:
    image_bytes = f.read()

image_b64 = base64.b64encode(image_bytes).decode("utf-8")

print("Image loaded:", len(image_bytes), "bytes")
print()
print("Submitting image-to-video request...")
print("This test generates ONE clip only.")
print()

url = "https://gen.pollinations.ai/image"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

payload = {
    "model": VIDEO_MODEL,
    "prompt": PROMPT,
    "image": image_b64,
    "duration": 5,
    "aspectRatio": "9:16",
}

try:
    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=600,
    )

    print("HTTP:", response.status_code)
    print("Content-Type:", response.headers.get("content-type"))

    if response.status_code != 200:
        print()
        print("API ERROR:")
        print(response.text[:5000])
        raise SystemExit(1)

    content_type = response.headers.get(
        "content-type",
        "",
    ).lower()

    if "video" not in content_type and not response.content.startswith(
        b"\x00\x00\x00"
    ):
        print()
        print("WARNING: Response does not look like a video.")
        print(response.text[:2000])
        raise SystemExit(1)

    with open(OUTPUT_PATH, "wb") as f:
        f.write(response.content)

    print()
    print("=" * 60)
    print("SUCCESS")
    print("=" * 60)
    print("Video saved:")
    print(os.path.abspath(OUTPUT_PATH))
    print()
    print("Open the MP4 and check whether the dinosaur itself moves.")

except requests.RequestException as exc:
    print()
    print("REQUEST FAILED:")
    print(type(exc).__name__)
    print(exc)