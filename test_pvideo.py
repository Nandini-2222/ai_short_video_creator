import os
from pathlib import Path

import replicate
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("REPLICATE_API_TOKEN")

if not token:
    raise RuntimeError("REPLICATE_API_TOKEN is not set")

print("Replicate token loaded successfully.")
print("Starting P-Video test...")
print("This may take a little while...")

client = replicate.Client(api_token=token)

prompt = """
Vertical cinematic science documentary shot.

A massive dying star floats in deep space.
The star violently contracts under its own gravity.
Its outer layers begin expanding outward while the brilliant
stellar core rapidly collapses inward.

Show REALISTIC PHYSICAL MOTION:
- the star slowly rotates
- the surface churns and boils
- glowing plasma moves across the surface
- the core visibly contracts
- surrounding gas expands outward
- the camera slowly pushes toward the collapsing core
- cinematic depth and parallax
- realistic astrophysical appearance
- dramatic but scientifically grounded

The scene should feel like a premium YouTube science documentary.

No text.
No captions.
No logos.
No people.
No cartoon style.
No static image.
The camera and astronomical objects must visibly move throughout the shot.
"""

output = client.run(
    "prunaai/p-video",
    input={
        "prompt": prompt,
        "duration": 5,
        "fps": 24,
        "resolution": "720p",
        "aspect_ratio": "9:16",
        "draft": False,
        "save_audio": False,
        "prompt_upsampling": True,
    },
)

output_dir = Path("outputs")
output_dir.mkdir(exist_ok=True)

output_path = output_dir / "pvideo_test.mp4"

with open(output_path, "wb") as f:
    f.write(output.read())

print()
print("=" * 60)
print("VIDEO GENERATED SUCCESSFULLY")
print("=" * 60)
print(f"Saved to: {output_path.resolve()}")
print("=" * 60)