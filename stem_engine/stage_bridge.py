
"""
Connect Streamlit to individual educational
generation stages without importing Manim.
"""

import json
import os
import subprocess

from pathlib import Path
from uuid import uuid4

from stem_engine.pipeline_bridge import (
    PROJECT_ROOT,
    MANIM_PYTHON,
)


def run_educational_stage(
    stage,
    payload,
    timeout=900,
):

    if stage not in ("script",):
        raise ValueError(
            f"Unsupported stage: {stage}"
        )

    if not MANIM_PYTHON.is_file():
        raise FileNotFoundError(
            f"Manim Python not found: {MANIM_PYTHON}"
        )

    run_dir = (
        PROJECT_ROOT
        / "outputs"
        / "educational_workflow"
        / uuid4().hex
    )

    run_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    input_path = run_dir / "input.json"
    output_path = run_dir / "output.json"
    log_path = run_dir / "worker.log"

    input_path.write_text(
        json.dumps(
            payload,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    command = [
        str(MANIM_PYTHON),
        "-u",
        "-m",
        "stem_engine.stage_worker",
        "--stage", stage,
        "--input", str(input_path),
        "--output", str(output_path),
    ]

    environment = os.environ.copy()

    environment.pop("PYTHONHOME", None)
    environment.pop("PYTHONPATH", None)

    environment["PYTHONIOENCODING"] = "utf-8"
    environment["PYTHONUNBUFFERED"] = "1"

    environment["VIRTUAL_ENV"] = str(
        MANIM_PYTHON.parent.parent
    )

    environment["PATH"] = (
        str(MANIM_PYTHON.parent)
        + os.pathsep
        + environment.get("PATH", "")
    )

    try:

        with log_path.open(
            "w",
            encoding="utf-8",
        ) as log_file:

            process = subprocess.run(
                command,
                cwd=str(PROJECT_ROOT),
                env=environment,
                stdout=log_file,
                stderr=subprocess.STDOUT,
                timeout=timeout,
                check=False,
            )

    except subprocess.TimeoutExpired:

        return {
            "status": "failed",
            "stage": stage,
            "error": "Stage execution timed out.",
            "log_path": str(log_path),
        }

    if not output_path.is_file():

        return {
            "status": "failed",
            "stage": stage,
            "error": "Worker returned no output.",
            "return_code": process.returncode,
            "log_path": str(log_path),
        }

    result = json.loads(
        output_path.read_text(
            encoding="utf-8"
        )
    )

    result["log_path"] = str(log_path)
    result["output_path"] = str(output_path)
    result["return_code"] = process.returncode
    result["execution_environment"] = "manim_venv"

    if process.returncode != 0:
        result["status"] = "failed"

    return result
