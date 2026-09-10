"""
Voice Agent
===========
Local Windows text-to-speech for the YouTube Creator Studio.

Purpose:
- Extract scene narration from the existing final production script.
- Generate one WAV file per scene using pyttsx3.
- Measure the generated audio durations.
- Combine the scene WAV files into one narration track when possible.
- Remain topic-independent and offline.

No Gemini, Tavily, Ollama, or web requests are used here.
"""

from __future__ import annotations

import re
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pyttsx3


DEFAULT_OUTPUT_DIR = Path("outputs") / "voice"
DEFAULT_RATE = 165
DEFAULT_VOLUME = 1.0


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def _word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text or ""))


def _duration_wav(path: Path) -> float:
    with wave.open(str(path), "rb") as audio:
        frames = audio.getnframes()
        rate = audio.getframerate()
        return frames / float(rate) if rate else 0.0


def _scene_narration_from_text(script_text: str) -> List[Dict[str, Any]]:
    """
    Parse the production-script format used by the current Script Agent.

    Expected pattern:
        ## Scene 1
        ...
        ### Narration
        spoken text
        ### Voice Over Style
        ...
    """
    text = _clean_text(script_text)
    if not text:
        return []

    matches = list(
        re.finditer(
            r"(?im)^\s*#{1,6}\s*scene\s+(\d+)\s*$",
            text,
        )
    )

    scenes: List[Dict[str, Any]] = []

    for index, match in enumerate(matches):
        scene_number = int(match.group(1))
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[start:end]

        narration_match = re.search(
            r"(?ims)^\s*#{1,6}\s*narration\s*$\s*(.*?)(?=^\s*#{1,6}\s+|\Z)",
            block,
        )

        narration = ""
        if narration_match:
            narration = narration_match.group(1).strip()

        # Remove accidental markdown fences and obvious empty markers.
        narration = re.sub(r"^```(?:text|markdown)?\s*", "", narration, flags=re.I)
        narration = re.sub(r"\s*```$", "", narration)
        narration = narration.strip()

        if narration and narration.lower() not in {"none", "n/a", "-"}:
            scenes.append(
                {
                    "scene_number": scene_number,
                    "narration": narration,
                    "word_count": _word_count(narration),
                }
            )

    return scenes


def _scene_narration_from_dict(value: Any) -> List[Dict[str, Any]]:
    """Extract narration from common structured script dictionaries."""
    if not isinstance(value, dict):
        return []

    raw_scenes = value.get("scenes")
    if not isinstance(raw_scenes, (list, tuple)):
        return []

    scenes: List[Dict[str, Any]] = []

    for index, scene in enumerate(raw_scenes, start=1):
        if not isinstance(scene, dict):
            continue

        narration = ""
        for key in ("narration", "voiceover", "voice_over", "voice over"):
            candidate = scene.get(key)
            if candidate:
                narration = _clean_text(candidate)
                break

        if not narration:
            continue

        scene_number = scene.get("scene_number", index)

        try:
            scene_number = int(scene_number)
        except (TypeError, ValueError):
            scene_number = index

        scenes.append(
            {
                "scene_number": scene_number,
                "narration": narration,
                "word_count": _word_count(narration),
            }
        )

    return scenes


def extract_scene_narrations(script: Any) -> List[Dict[str, Any]]:
    """
    Public helper for extracting scene narration from either:
    - a production-script string,
    - a structured dict containing scenes,
    - a dict containing a nested script/content/output field.
    """
    if isinstance(script, dict):
        scenes = _scene_narration_from_dict(script)
        if scenes:
            return scenes

        for key in ("script", "content", "output", "text", "generated_script"):
            nested = script.get(key)
            if nested:
                scenes = extract_scene_narrations(nested)
                if scenes:
                    return scenes

    if isinstance(script, str):
        return _scene_narration_from_text(script)

    return []


def _create_engine(rate: int = DEFAULT_RATE, volume: float = DEFAULT_VOLUME):
    engine = pyttsx3.init()
    engine.setProperty("rate", int(rate))
    engine.setProperty("volume", float(volume))
    return engine


def _select_voice(engine: Any, voice_id: Optional[str] = None) -> Optional[str]:
    voices = engine.getProperty("voices") or []

    if not voice_id:
        return None

    for voice in voices:
        if str(getattr(voice, "id", "")) == voice_id:
            engine.setProperty("voice", voice.id)
            return voice.id

    return None


def list_voices() -> List[Dict[str, str]]:
    """Return installed pyttsx3 voices available on this Windows machine."""
    engine = _create_engine()
    result: List[Dict[str, str]] = []

    for voice in engine.getProperty("voices") or []:
        voice_id = _clean_text(getattr(voice, "id", ""))
        name = _clean_text(getattr(voice, "name", ""))

        if voice_id:
            result.append(
                {
                    "id": voice_id,
                    "name": name or voice_id,
                }
            )

    try:
        engine.stop()
    except Exception:
        pass

    return result


def _safe_filename(name: str) -> str:
    name = re.sub(r"[^A-Za-z0-9._-]+", "_", name)
    return name.strip("._") or "voice"


def generate_scene_voice(
    narration: str,
    output_path: str | Path,
    *,
    rate: int = DEFAULT_RATE,
    volume: float = DEFAULT_VOLUME,
    voice_id: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate one WAV narration file."""
    narration = _clean_text(narration)
    if not narration:
        raise ValueError("Narration is empty.")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    engine = _create_engine(rate=rate, volume=volume)
    _select_voice(engine, voice_id)

    try:
        engine.save_to_file(narration, str(path))
        engine.runAndWait()
    finally:
        try:
            engine.stop()
        except Exception:
            pass

    if not path.exists() or path.stat().st_size == 0:
        raise RuntimeError(f"Voice engine did not create an audio file: {path}")

    duration = _duration_wav(path)

    return {
        "path": str(path),
        "duration_seconds": round(duration, 3),
        "word_count": _word_count(narration),
        "narration": narration,
    }


def generate_voice_package(
    script: Any,
    *,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
    rate: int = DEFAULT_RATE,
    volume: float = DEFAULT_VOLUME,
    voice_id: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Generate scene-by-scene narration audio.

    Returns a package suitable for storing in Streamlit session state and
    passing to Video Creator later.
    """
    scenes = extract_scene_narrations(script)

    if not scenes:
        raise ValueError(
            "No scene narration was found in the supplied script. "
            "Expected a final production script with Scene/ Narration sections."
        )

    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    generated: List[Dict[str, Any]] = []

    for scene in scenes:
        number = int(scene["scene_number"])
        path = output / f"scene_{number:02d}.wav"

        result = generate_scene_voice(
            scene["narration"],
            path,
            rate=rate,
            volume=volume,
            voice_id=voice_id,
        )
        result["scene_number"] = number
        generated.append(result)

    total_duration = sum(item["duration_seconds"] for item in generated)
    total_words = sum(item["word_count"] for item in generated)

    package: Dict[str, Any] = {
        "status": "completed",
        "scenes": generated,
        "scene_count": len(generated),
        "total_words": total_words,
        "total_duration_seconds": round(total_duration, 3),
        "output_dir": str(output),
        "rate": int(rate),
        "volume": float(volume),
        "voice_id": voice_id or "",
        "combined_audio": "",
    }

    combined = _combine_wav_files(
        [Path(item["path"]) for item in generated],
        output / "full_narration.wav",
    )

    if combined:
        package["combined_audio"] = str(combined)

    return package


def _combine_wav_files(paths: List[Path], output_path: Path) -> Optional[Path]:
    """
    Combine compatible PCM WAV files without requiring FFmpeg.
    Returns None if the files are not compatible.
    """
    if not paths:
        return None

    try:
        with wave.open(str(paths[0]), "rb") as first:
            params = first.getparams()
            frames = [first.readframes(first.getnframes())]

            for path in paths[1:]:
                with wave.open(str(path), "rb") as current:
                    current_params = current.getparams()

                    if (
                        current_params.nchannels != params.nchannels
                        or current_params.sampwidth != params.sampwidth
                        or current_params.framerate != params.framerate
                        or current_params.comptype != params.comptype
                    ):
                        return None

                    frames.append(current.readframes(current.getnframes()))

        output_path.parent.mkdir(parents=True, exist_ok=True)

        with wave.open(str(output_path), "wb") as combined:
            combined.setparams(params)
            for chunk in frames:
                combined.writeframes(chunk)

        return output_path if output_path.exists() else None

    except (OSError, wave.Error):
        return None


def format_voice_package(package: Dict[str, Any]) -> str:
    """Human-readable summary for the Streamlit UI."""
    lines = [
        "Voice Generation Complete",
        f"Scenes: {package.get('scene_count', 0)}",
        f"Words: {package.get('total_words', 0)}",
        f"Duration: {package.get('total_duration_seconds', 0):.1f} seconds",
    ]

    for scene in package.get("scenes", []):
        lines.append(
            f"Scene {scene.get('scene_number')}: "
            f"{scene.get('word_count', 0)} words, "
            f"{scene.get('duration_seconds', 0):.1f} seconds"
        )

    return "\n".join(lines)


__all__ = [
    "extract_scene_narrations",
    "list_voices",
    "generate_scene_voice",
    "generate_voice_package",
    "format_voice_package",
]
