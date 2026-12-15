
"""Selection-aware approval checks for educational narration."""

def selection_key(run_directory, voice_id, rate):
    return (str(run_directory), str(voice_id), int(rate))


def request_selection(state, selection):
    pending = dict(state.get("edu_pending_voice_selections", {}))
    pending[selection[0]] = tuple(selection)
    state["edu_pending_voice_selections"] = pending


def approval_error(state, voice):

    if not voice:
        return "Prepare educational narration first."

    if voice.get("status") != "voice_prepared":
        return "An approved narration is required."

    if not voice.get("duration_report", {}).get("rendering_allowed"):
        return "Narration duration validation is incomplete."

    run = str(voice.get("run_directory", ""))

    pending = state.get(
        "edu_pending_voice_selections", {}
    ).get(run)

    if pending is None:
        return None

    approved = voice.get("requested_voice_selection")

    if approved is None:
        approved = state.get("edu_approved_voice_selection")

    if not approved or tuple(approved) != tuple(pending):
        return (
            "Your narrator or speaking speed has changed. "
            "Prepare Educational Voice again before rendering."
        )

    return None
