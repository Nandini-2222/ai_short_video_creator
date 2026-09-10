import os
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Import the already-tested LTX helper from your full video agent.
from agents.video_agent import _image_to_video_ltx

def main():
    if len(sys.argv) >= 2:
        image_path = Path(sys.argv[1])
    else:
        image_path = Path("outputs/video/generated_scenes/character_images/scene_01.jpg")

    if not image_path.exists():
        print()
        print("ERROR: Source image was not found:")
        print(image_path.resolve())
        print()
        print("Run one Character Story video once with CHARACTER_VIDEO_MODE=auto")
        print("so that AI Horde creates scene_01.jpg, then run this test again.")
        sys.exit(1)

    api_key = os.getenv("LTX_API_KEY", "").strip()
    if not api_key:
        print()
        print("ERROR: LTX_API_KEY is missing from .env")
        print()
        print("Add:")
        print("LTX_API_KEY=YOUR_KEY_HERE")
        print()
        print("Do not paste your key into this chat.")
        sys.exit(1)

    output_path = Path("outputs/video/ltx_test_scene.mp4")

    prompt = (
        "Animate this exact cartoon scene naturally. "
        "Keep the character's identity, species, colors, face, clothing, "
        "accessories, and 2D cartoon style unchanged. "
        "The character performs the action shown in the scene with visible "
        "body, arm and leg movement. Add subtle environmental movement such "
        "as leaves or grass when appropriate. Smooth continuous motion, "
        "natural character movement, no morphing, no new characters, no text."
    )

    print("=" * 60)
    print("LTX IMAGE-TO-VIDEO TEST")
    print("=" * 60)
    print("Image :", image_path.resolve())
    print("Output:", output_path.resolve())
    print("Length: 5 seconds")
    print("Model :", os.getenv("LTX_MODEL", "ltx-2-5-fast"))
    print("Size  :", os.getenv("LTX_RESOLUTION", "720x1280"))
    print()
    print("Generating ONE clip only...")
    print("This does NOT generate all six scenes.")
    print()

    _image_to_video_ltx(
        image_path=image_path,
        output_path=output_path,
        motion_prompt=prompt,
        duration=5,
    )

    print()
    print("=" * 60)
    print("SUCCESS")
    print("=" * 60)
    print("Video:", output_path.resolve())
    print()
    print("Open that MP4 and check whether the character itself moves.")
    print("If it looks good, we can enable LTX in the full six-scene pipeline.")

if __name__ == "__main__":
    main()
