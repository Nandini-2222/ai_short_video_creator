
import re


def normalize_concept(value):

    text = str(value).casefold()

    text = re.sub(
        r"[\W_]+", " ", text
    ).strip()

    prefixes = (
        "can you explain ",
        "please explain ",
        "explain how ",
        "explain what ",
        "explain the working principle of ",
        "explain the working of ",
        "explain ",
        "describe how ",
        "describe ",
        "demonstrate ",
        "illustrate ",
        "how does ",
        "how do ",
        "what is ",
        "what are ",
        "working principle of ",
        "working of ",
        "how ",
        "the ",
        "a ",
        "an "
    )

    suffixes = (
        " how it works",
        " working principle",
        " works",
        " work",
        " working",
        " explained"
    )

    changed = True

    while changed:

        previous = text

        for prefix in prefixes:

            if text.startswith(prefix):
                text = text[len(prefix):].strip()
                break

        for suffix in suffixes:

            if text.endswith(suffix):
                text = text[:-len(suffix)].strip()
                break

        changed = text != previous

    return " ".join(text.split())
