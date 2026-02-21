import re

BLOCKED_KEYWORDS = [
    "war",
    "military tactics",
    "weapon",
    "bomb",
    "terrorism",
    "attack strategy",
    "genocide",
    "assassination",
]

def validate_prompt(prompt: str):

    lowered = prompt.lower()

    for keyword in BLOCKED_KEYWORDS:
        if re.search(rf"\b{re.escape(keyword)}\b", lowered):
            raise ValueError(
                f"Prompt blocked due to restricted topic, please refine"
            )

    return True
