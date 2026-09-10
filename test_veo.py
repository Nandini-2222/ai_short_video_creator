import os
import time
from pathlib import Path

# Load the project's .env without exposing the API key.
env_path = Path(".env")
if env_path.exists():
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise SystemExit("GEMINI_API_KEY was not found in .env")

try:
    from google import genai
    from google.genai import types
except ImportError:
    raise SystemExit(
        "The Google GenAI SDK is not installed. Run: pip install -U google-genai"
    )

client = genai.Client(api_key=api_key)

prompt = """
A polished 3D animated children's adventure scene for a YouTube Short.
Toby is a small cute green dinosaur with big expressive eyes and a bright
orange backpack. He runs through a colorful forest after spotting a tiny
red kite stuck high in a tree. He looks determined and excited, his backpack
bounces naturally as he runs, leaves and grass move in the breeze, and the
camera smoothly follows him from a low three-quarter angle. High-quality
family animation, expressive character acting, appealing cinematic
composition, rich colorful environment, natural motion, strong depth,
professional animated-film quality. Portrait 9:16. No text, no subtitles,
no watermark.
"""

print("Starting Veo test generation...")
print("This is an asynchronous job and may take a few minutes.")

operation = client.models.generate_videos(
    model="veo-3.1-generate-preview",
    prompt=prompt,
    config=types.GenerateVideosConfig(
        aspect_ratio="9:16",
        resolution="1080p",
    ),
)

while not operation.done:
    print("Veo is generating the video...")
    time.sleep(10)
    operation = client.operations.get(operation)

if getattr(operation, "error", None):
    raise SystemExit(f"Veo generation failed: {operation.error}")

videos = operation.response.generated_videos
if not videos:
    raise SystemExit("Veo finished but returned no video.")

output = Path("outputs") / "veo_test"
output.mkdir(parents=True, exist_ok=True)
destination = output / "toby_veo_test.mp4"

client.files.download(
    file=videos[0].video,
    destination=str(destination),
)

print()
print("SUCCESS!")
print(f"Test video saved to: {destination.resolve()}")
print("Open the MP4 and confirm that Toby has REAL movement.")
