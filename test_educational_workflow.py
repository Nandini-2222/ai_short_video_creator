from stem_engine.educational_workflow import (
    set_workflow_topic,
    update_workflow_settings,
    save_workflow_stage,
    get_workflow,
    get_workflow_progress,
)


state = {}

# Test 1: Broad STEM topic
workflow = set_workflow_topic(
    state,
    "Artificial Intelligence",
)

assert workflow["topic"] == "Artificial Intelligence"

print("TEST 1 PASSED: Broad STEM topic accepted")


# Test 2: Research output
save_workflow_stage(
    state,
    "research",
    {
        "topic": "Artificial Intelligence",
        "summary": "Introduction to AI and its applications.",
    },
)

print("TEST 2 PASSED: Research stored")


# Test 3: Educational settings
update_workflow_settings(
    state,
    level="beginner",
    dimension="auto",
)

print("TEST 3 PASSED: Educational settings stored")


# Test 4: Story Planner
save_workflow_stage(
    state,
    "story_plan",
    {
        "topic": "Artificial Intelligence",
        "scene_count": 6,
    },
)

print("TEST 4 PASSED: Story plan stored")


# Test 5: Script
save_workflow_stage(
    state,
    "script",
    {"scenes": ["Introduction to AI"]},
)

print("TEST 5 PASSED: Script stored")


# Test 6: Voice
save_workflow_stage(
    state,
    "voice",
    {"audio_path": "test.wav"},
)

print("TEST 6 PASSED: Voice stored")


# Test 7: Animation
save_workflow_stage(
    state,
    "animation",
    {"visual_paths": ["test.mp4"]},
)

print("TEST 7 PASSED: Animation stored")


# Test 8: Video
save_workflow_stage(
    state,
    "video",
    {"final_video_path": "final.mp4"},
)

assert get_workflow_progress(state)["progress"] == 100

print("TEST 8 PASSED: Complete workflow")


# Test 9: Script regeneration
save_workflow_stage(
    state,
    "script",
    {"scenes": ["Updated AI explanation"]},
)

workflow = get_workflow(state)

assert workflow["voice"] is None
assert workflow["animation"] is None
assert workflow["video"] is None

print("TEST 9 PASSED: Old downstream outputs cleared")


# Test 10: New topic
set_workflow_topic(
    state,
    "Water Molecule",
)

workflow = get_workflow(state)

assert workflow["research"] is None
assert workflow["script"] is None
assert workflow["topic"] == "Water Molecule"

print("TEST 10 PASSED: New topic reset")


# Test 11: Incorrect workflow order
try:
    save_workflow_stage(
        state,
        "video",
        {"path": "invalid.mp4"},
    )
except ValueError:
    print("TEST 11 PASSED: Invalid stage order rejected")
else:
    raise AssertionError("Stage validation failed")


print("\nALL WORKFLOW TESTS PASSED")