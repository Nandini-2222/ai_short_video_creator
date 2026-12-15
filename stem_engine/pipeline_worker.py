
"""
Execute the educational pipeline inside manim_venv.
"""

import argparse
import json
import traceback


EVENT_PREFIX = "EDU_EVENT:"


def emit_event(event_type, payload):

    print(
        EVENT_PREFIX + json.dumps(
            {
                "type": event_type,
                "payload": payload,
            },
            ensure_ascii=True,
        ),
        flush=True,
    )


def progress_callback(event):

    emit_event("progress", event)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("--topic", required=True)
    parser.add_argument("--level", default="beginner")
    parser.add_argument("--dimension", default="auto")
    parser.add_argument("--width", type=int, default=720)
    parser.add_argument("--height", type=int, default=1280)
    parser.add_argument("--fps", type=int, default=30)

    args = parser.parse_args()

    try:

        from stem_engine.educational_pipeline import (
            generate_complete_educational_video,
        )

        result = generate_complete_educational_video(
            topic=args.topic,
            level=args.level,
            dimension=args.dimension,
            width=args.width,
            height=args.height,
            fps=args.fps,
            progress_callback=progress_callback,
        )

        emit_event("result", result)

        return 0 if result.get("status") == "success" else 1

    except Exception as exc:

        traceback.print_exc()

        emit_event(
            "result",
            {
                "status": "failed",
                "topic": args.topic,
                "failed_stage": "pipeline_worker",
                "error": str(exc),
            },
        )

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
