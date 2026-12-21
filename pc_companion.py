"""ROHIT AI V2 - safe PC action planner.

This module only creates an allow-listed plan. It does NOT execute commands.
The Render-hosted web app cannot directly control a user's PC. A separate,
locally installed and authenticated PC companion is required for that feature.
"""

ALLOWED_ACTIONS = frozenset({
    "open_notepad",
    "open_calculator",
    "open_browser",
    "show_time",
})

KEYWORDS = {
    "open_notepad": ("notepad", "नोटपैड"),
    "open_calculator": ("calculator", "calc", "कैलकुलेटर"),
    "open_browser": ("browser", "chrome", "ब्राउज़र"),
    "show_time": ("show time", "current time", "समय बताओ"),
}

def plan_command(command):
    if not isinstance(command, str):
        return {"action": "none", "requires_confirmation": False,
                "message": "Invalid command."}
    normalized = command.casefold().strip()
    for action, words in KEYWORDS.items():
        if any(word in normalized for word in words):
            return {
                "action": action,
                "requires_confirmation": True,
                "message": "PC companion ki permission ke baad hi action chalega.",
            }
    return {"action": "none", "requires_confirmation": False,
            "message": "Command abhi supported nahi hai."}
