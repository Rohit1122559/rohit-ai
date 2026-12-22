"""ROHIT AI Windows PC Companion - permission-based local actions."""
import os
import sys
import subprocess
import webbrowser
from datetime import datetime

ACTIONS = {
    "notepad": "open_notepad",
    "calculator": "open_calculator",
    "browser": "open_browser",
    "time": "show_time",
}

def plan_command(command):
    if not isinstance(command, str):
        return {"action": "none", "requires_confirmation": False}
    text = command.casefold()
    for word, action in ACTIONS.items():
        if word in text:
            return {
                "action": action,
                "requires_confirmation": action != "show_time",
                "message": "User permission required."
            }
    return {"action": "none", "requires_confirmation": False,
            "message": "Command not supported."}

def execute_action(action):
    if action == "show_time":
        print("Current time:", datetime.now().strftime("%d-%m-%Y %I:%M:%S %p"))
        return
    if os.name != "nt":
        print("Please run this companion on Windows.")
        return
    if action == "open_notepad":
        subprocess.Popen(["notepad.exe"])
    elif action == "open_calculator":
        subprocess.Popen(["calc.exe"])
    elif action == "open_browser":
        webbrowser.open("https://www.google.com")
    else:
        print("Action not allowed.")
        return
    print("ROHIT AI: Action completed.")

def main():
    if os.name != "nt":
        print("ROHIT AI Windows Companion. Run this file on Windows.")
        return
    print("ROHIT AI WINDOWS COMPANION")
    print("Type: notepad, calculator, browser, time or exit")
    while True:
        command = input("\nYou: ").strip()
        if command.casefold() in ("exit", "quit"):
            break
        plan = plan_command(command)
        action = plan["action"]
        if action == "none":
            print("ROHIT AI: Command not supported.")
            continue
        if plan["requires_confirmation"]:
            confirm = input("Allow this PC action? (yes/no): ").strip().casefold()
            if confirm not in ("yes", "y"):
                print("ROHIT AI: Cancelled.")
                continue
        execute_action(action)

if __name__ == "__main__":
    main()
