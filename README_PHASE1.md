# STEM Engine — Phase 1

This is a small, additive Phase 1 foundation for the existing AI Short Video Creator repository.

## What Phase 1 does

- Recognizes a small set of registered STEM/engineering concepts using deterministic keyword matching.
- Returns a structured concept result.
- Builds a six-scene teaching plan in 2D or 3D mode.
- Validates the result and scene plan.
- Safely reports unsupported topics instead of pretending it can animate them.

## What Phase 1 does NOT do yet

- It does not render Manim or Blender animations.
- It does not call Qwen.
- It does not alter the existing Video Creator page or video assembly pipeline.
- `renderer_status: planned` means an animation renderer has not been implemented.

## Installation

Copy the `stem_engine` folder into the root of the existing repository, beside `app.py`.

No new Python package is required for Phase 1. It uses the Python standard library.

## Run the smoke test

From the repository root:

```powershell
python --version
python -m stem_engine.phase1_demo
```

Expected: free fall, gradient descent, CNN and Ohm's law are matched to registry entries and receive six-scene plans. An unrelated topic is marked unsupported.

## Add a concept

Add a new entry to `CONCEPTS` in `stem_engine/concept_registry.py`. Include:
- unique concept ID
- display name and subject
- aliases and keywords
- clear description
- learning objectives
- required inputs
- visualization types
- renderer status

A registry entry alone does not implement the mathematics or animation. A tested calculation module and renderer are required in later phases.

## Next phase

Phase 2 will implement a deterministic calculation module and first actual Manim animation for a selected concept, then connect its six clips to the existing `build_video_package()` function.
