import os
from pathlib import Path

import replicate
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("REPLICATE_API_TOKEN")

if not token:
    raise RuntimeError("REPLICATE_API_TOKEN is not loaded.")

print("Replicate token loaded successfully.")
print("Starting video generation...")
print("This may take several minutes.")

prompt = """
Vertical 9:16 cinematic educational science video.

A massive blue-white star floating in deep space near the end of its life.
The star violently becomes unstable and its outer layers begin expanding.
The camera slowly pushes toward the star.
The surface visibly churns with powerful stellar activity.
The star suddenly collapses inward under its own gravity.
A dramatic explosion of stellar material expands outward while the center rapidly
contracts into a tiny, extremely dense dark object.
Cosmic dust and glowing gas move naturally through space.

Realistic astrophysics-inspired visualization.
Cinematic lighting.
High detail.
Smooth continuous motion.
Dynamic camera movement.
Strong sense of depth.
Professional documentary-style science footage.

No text.
No labels.
No logos.
No watermark.
No cartoon style.
No static image.
"""

# IMPORTANT:
# We first test the currently available model through Replicate.
# If this model is unavailable on your account, the error will tell us exactly
# which model/API format needs to be used.

output = replicate.run(
    "minimax/video-01",
    input={
        "prompt": prompt,
        "prompt_optimizer": True,
    },
)

print("Generation finished.")
print("Output:", output)

# Replicate can return a FileOutput or a URL-like object.
output_dir = Path("outputs")
output_dir.mkdir(exist_ok=True)

output_path = output_dir / "test_scene.mp4"

if hasattr(output, "read"):
    output_path.write_bytes(output.read())
elif isinstance(output, str):
    import requests

    response = requests.get(output, timeout=300)
    response.raise_for_status()
    output_path.write_bytes(response.content)
else:
    # Some Replicate versions return a file-like object that can be converted
    # to bytes.
    try:
        output_path.write_bytes(bytes(output))
    except Exception:
        print("Could not automatically save the returned output.")
        print("Returned object:", repr(output))
        raise

print()
print("SUCCESS!")
print("Video saved to:")
print(output_path.resolve())