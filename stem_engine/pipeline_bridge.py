
"""
Connect the original Streamlit environment
with the separate Manim environment.
"""

import json
import os
import subprocess

from pathlib import Path
from collections import deque


PROJECT_ROOT = Path(__file__).resolve().parents[1]

MANIM_PYTHON = (
    PROJECT_ROOT
    / "manim_venv"
    / "Scripts"
    / "python.exe"
)

EVENT_PREFIX = "EDU_EVENT:"


def run_educational_pipeline(
    topic,
    level="beginner",
    dimension="auto",
    width=720,
    height=1280,
    fps=30,
    progress_callback=None,
):

    if not MANIM_PYTHON.is_file():

        return {
            "status": "failed",
            "failed_stage": "environment_validation",
            "error": (
                f"Manim Python not found: {MANIM_PYTHON}"
            ),
        }

    command = [
        str(MANIM_PYTHON),
        "-u",
        "-m",
        "stem_engine.pipeline_worker",
        "--topic", str(topic),
        "--level", str(level),
        "--dimension", str(dimension),
        "--width", str(width),
        "--height", str(height),
        "--fps", str(fps),
    ]

    environment = os.environ.copy()

    environment["PYTHONUNBUFFERED"] = "1"
    environment["PYTHONIOENCODING"] = "utf-8"

    environment.pop("PYTHONHOME", None)
    environment.pop("PYTHONPATH", None)

    environment["VIRTUAL_ENV"] = str(
        MANIM_PYTHON.parent.parent
    )

    environment["PATH"] = (
        str(MANIM_PYTHON.parent)
        + os.pathsep
        + environment.get("PATH", "")
    )

    result = None
    process = None

    recent_logs = deque(maxlen=100)

    try:

        print(
            "[PIPELINE BRIDGE] Starting Manim worker",
            flush=True,
        )

        process = subprocess.Popen(
            command,
            cwd=str(PROJECT_ROOT),
            env=environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )

        for raw_line in process.stdout:

            line = raw_line.strip()

            if not line:
                continue

            if line.startswith(EVENT_PREFIX):

                try:

                    event = json.loads(
                        line[len(EVENT_PREFIX):]
                    )

                except json.JSONDecodeError:

                    recent_logs.append(line)
                    continue

                event_type = event.get("type")
                payload = event.get("payload", {})

                if event_type == "progress":

                    if progress_callback:

                        try:

                            progress_callback(payload)

                        except Exception as exc:

                            print(
                                "[PIPELINE BRIDGE] "
                                f"Progress callback error: {exc}",
                                flush=True,
                            )

                elif event_type == "result":

                    result = payload

            else:

                recent_logs.append(line)

                print(line, flush=True)

        return_code = process.wait()

        if result is None:

            return {
                "status": "failed",
                "topic": topic,
                "failed_stage": "pipeline_bridge",
                "error": (
                    "Worker exited without returning "
                    "a generation report."
                ),
                "return_code": return_code,
                "worker_logs": list(recent_logs),
            }

        result["worker_return_code"] = return_code

        result["execution_environment"] = (
            "manim_venv"
        )

        if return_code != 0:

            result["status"] = "failed"

            result.setdefault(
                "error",
                f"Worker exited with code {return_code}",
            )

            result["worker_logs"] = list(recent_logs)

        print(
            "[PIPELINE BRIDGE] Completed:",
            result.get("status"),
            flush=True,
        )

        return result

    except Exception as exc:

        return {
            "status": "failed",
            "topic": topic,
            "failed_stage": "pipeline_bridge",
            "error": str(exc),
            "worker_logs": list(recent_logs),
        }

    finally:

        if process is not None:

            if process.poll() is None:

                process.terminate()

                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()

            if process.stdout is not None:

                process.stdout.close()
