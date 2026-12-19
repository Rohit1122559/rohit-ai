"""
ROHIT AI - PC Companion
Permission-based command planner.
No PC action is executed by this module.
"""

ALLOWED_ACTIONS = {
    "open_notepad",
    "open_calculator",
    "open_browser",
    "show_time",
}

def plan_command(command):
    if not isinstance(command, str):
        return {"action": "none", "message": "Invalid command."}

    command = command.lower().strip()

    if any(word in command for word in ["notepad", "नोटपैड"]):
        action = "open_notepad"
    elif any(word in command for word in ["calculator", "calc", "कैलकुलेटर"]):
        action = "open_calculator"
    elif any(word in command for word in ["browser", "chrome", "ब्राउज़र"]):
        action = "open_browser"
    else:
        return {
            "action": "none",
            "message": "Command abhi supported nahi hai."
        }

    return {
        "action": action,
        "requires_confirmation": True,
        "message": "PC par action karne se pehle permission zaroori hai."
    }
