
from flask import Blueprint, request, jsonify
from pathlib import Path
from datetime import datetime, timezone
import json
from threading import Lock

scheduler_bp = Blueprint("rohit_scheduler", __name__)
DATA_FILE = Path(__file__).resolve().parent / "data" / "reminders.json"
_LOCK = Lock()

def _load():
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        return []
    try:
        data = json.loads(DATA_FILE.read_text())
        return data if isinstance(data, list) else []
    except Exception:
        return []

def _save(items):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temp = DATA_FILE.with_suffix(".tmp")
    temp.write_text(json.dumps(items, ensure_ascii=False, indent=2))
    temp.replace(DATA_FILE)

@scheduler_bp.get("/api/pro/reminders")
def list_reminders():
    with _LOCK:
        return jsonify({"ok": True, "reminders": _load()})

@scheduler_bp.post("/api/pro/reminders")
def add_reminder():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    due_at = str(data.get("due_at", "")).strip()

    if not title or len(title) > 100:
        return jsonify({"ok": False, "error": "Title required (max 100 characters)."}), 400

    if due_at:
        try:
            datetime.fromisoformat(due_at.replace("Z", "+00:00"))
        except ValueError:
            return jsonify({"ok": False, "error": "Invalid ISO date/time."}), 400

    with _LOCK:
        items = _load()
        item = {
            "id": datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S%f"),
            "title": title,
            "due_at": due_at,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "completed": False
        }
        items.append(item)
        _save(items)

    return jsonify({"ok": True, "reminder": item}), 201

@scheduler_bp.delete("/api/pro/reminders/<reminder_id>")
def delete_reminder(reminder_id):
    with _LOCK:
        items = _load()
        updated = [x for x in items if x.get("id") != reminder_id]
        if len(updated) == len(items):
            return jsonify({"ok": False, "error": "Reminder not found."}), 404
        _save(updated)
    return jsonify({"ok": True, "deleted": reminder_id})
