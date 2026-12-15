
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import json
import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

SIZES = {
    "9:16": (576, 1024),
    "16:9": (1024, 576)
}

BACKGROUND = "#0C172A"
ACCENT = "#38BDF8"
WHITE = "#F1F5F9"


def load_font(size):

    candidates = [
        Path(os.environ.get("WINDIR", "C:/Windows"))
        / "Fonts" / "arialbd.ttf",
        "DejaVuSans-Bold.ttf"
    ]

    for candidate in candidates:
        try:
            return ImageFont.truetype(str(candidate), size)
        except OSError:
            continue

    raise RuntimeError("No scalable font available")


def wrap_text(draw, text, font, width):

    lines = []
    line = ""

    for word in text.split():

        candidate = (line + " " + word).strip()

        if draw.textlength(candidate, font=font) <= width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word

    if line:
        lines.append(line)

    return lines


def fit_title(draw, text, width, height):

    for size in range(76, 15, -2):

        font = load_font(size)
        lines = wrap_text(draw, text, font, width)

        if not lines:
            continue

        if (
            len(lines) * int(size * 1.25) <= height
            and all(
                draw.textlength(line, font=font) <= width
                for line in lines
            )
        ):
            return font, lines

    raise ValueError("Thumbnail title is too long")


def extract_frame(video_path, output, concept_id=1,
                  scenes=None):

    video_path = Path(video_path)

    if not video_path.is_file():
        raise FileNotFoundError(video_path)

    probe = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "json", str(video_path)
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=30
    )

    duration = float(
        json.loads(probe.stdout)["format"]["duration"]
    )

    # Prefer a middle teaching scene for the main cover.
    index = 2 if int(concept_id) == 1 else int(concept_id)-1

    durations = []

    for scene in scenes or []:

        value = (
            scene.get("duration_seconds")
            or scene.get("target_duration")
            or scene.get("target_duration_seconds")
            or 0
        )

        durations.append(float(value))

    if (
        durations
        and all(d > 0 for d in durations)
        and abs(sum(durations)-duration) <= duration*.05
    ):

        index = min(index, len(durations)-1)

        timestamp = (
            sum(durations[:index])
            + durations[index]*.72
        )

    else:

        index = min(index, 5)
        timestamp = duration * (index + .72) / 6

    timestamp = max(
        0,
        min(timestamp, duration-.1)
    )

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-ss", str(timestamp),
            "-i", str(video_path),
            "-frames:v", "1",
            "-update", "1",
            str(output)
        ],
        capture_output=True,
        check=True,
        timeout=60
    )

    if not Path(output).is_file():
        raise RuntimeError("Frame extraction failed")

    return timestamp


def compose_cover(concept, output, frame=None):

    ratio = concept.get("aspect_ratio", "9:16")

    if ratio not in SIZES:
        raise ValueError("Unsupported aspect ratio")

    w, h = SIZES[ratio]

    title = str(
        concept.get("subject")
        or concept.get("thumbnail_text")
        or ""
    ).strip()

    if not title:
        raise ValueError("Missing thumbnail topic")

    title = title.upper()

    image = Image.new("RGB", (w, h), BACKGROUND)
    draw = ImageDraw.Draw(image)

    margin = 32

    if frame is not None:

        if ratio == "9:16":

            title_height = 250

            visual_box = (
                w-2*margin,
                h-title_height-100
            )

            visual_center = (
                w//2,
                title_height+visual_box[1]//2+12
            )

            text_width = w-2*margin
            text_center = w//2

        else:

            title_height = h-130

            visual_box = (490, h-70)
            visual_center = (745, h//2)

            text_width = 440
            text_center = 250

        with Image.open(frame) as original:

            fitted = ImageOps.contain(
                original.convert("RGB"),
                visual_box,
                Image.Resampling.LANCZOS
            )

            image.paste(
                fitted,
                (
                    visual_center[0]-fitted.width//2,
                    visual_center[1]-fitted.height//2
                )
            )

        title_y = 90 if ratio == "9:16" else 125

    else:

        title_height = h-220
        text_width = w-2*margin
        text_center = w//2
        title_y = 130

    draw.rounded_rectangle(
        (margin, 30, margin+8, 65),
        radius=4,
        fill=ACCENT
    )

    draw.text(
        (margin+22, 47),
        "STEM EDUCATION",
        font=load_font(21),
        fill=ACCENT,
        anchor="lm"
    )

    font, lines = fit_title(
        draw,
        title,
        text_width,
        min(title_height, 165)
        if frame is not None and ratio == "9:16"
        else title_height
    )

    spacing = int(font.size*1.25)

    for i, line in enumerate(lines):

        draw.text(
            (text_center, title_y+i*spacing),
            line,
            font=font,
            fill=WHITE,
            anchor="mt"
        )

    if ratio == "9:16" or frame is None:

        draw.text(
            (w//2, h-35),
            "EXPLAINED SIMPLY",
            font=load_font(22),
            fill=ACCENT,
            anchor="mm"
        )

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    image.save(output, format="PNG")

    return output


def generate_educational_thumbnail(
    concept, output, video_path=None, scenes=None
):

    if video_path and Path(video_path).is_file():

        with TemporaryDirectory() as folder:

            frame = Path(folder) / "frame.png"

            extract_frame(
                video_path,
                frame,
                concept.get("id", 1),
                scenes
            )

            compose_cover(concept, output, frame)

        return Path(output), "Educational video frame"

    compose_cover(concept, output)

    return Path(output), "Offline educational cover"
