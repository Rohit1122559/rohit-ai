
import json
import os
import uuid
from pathlib import Path
from flask import Blueprint, jsonify, request, session

professional_bp = Blueprint("rohit_professional", __name__)
STORE = Path(__file__).parent / "instance" / "rohit_notes.json"

SKILLS = [
    {"id":"chat","name":"Gemini AI Chat","description":"Working Hindi and English Gemini conversation"},
    {"id":"memory","name":"Conversation Memory","description":"Recent conversation history and saved profile preferences"},
    {"id":"voice","name":"Voice Assistant","description":"Browser speech recognition and speech synthesis"},
    {"id":"notes","name":"Cloud Notes","description":"Save, view and delete notes through the server API"},
    {"id":"calculator","name":"Calculator","description":"Basic arithmetic through the existing assistant"},
    {"id":"daily","name":"Your World","description":"Gemini-generated daily learning updates"},
    {"id":"pc","name":"PC Companion","description":"Command planning only; Windows remote execution is not connected"}
]

def get_sid():
    if not session.get("session_id"):
        session["session_id"] = uuid.uuid4().hex
    return str(session["session_id"])

def read_store():
    try:
        if STORE.exists():
            data = json.loads(STORE.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        pass
    return {}

def write_store(data):
    STORE.parent.mkdir(parents=True, exist_ok=True)
    temp = STORE.with_suffix(".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, STORE)

@professional_bp.get("/api/pro/status")
def pro_status():
    return jsonify({
        "service": "ROHIT AI",
        "status": "online",
        "gemini_configured": bool(os.environ.get("GEMINI_API_KEY", "").strip()),
        "skills_available": len(SKILLS)
    })

@professional_bp.get("/api/pro/skills")
def pro_skills():
    return jsonify({"skills": SKILLS})

@professional_bp.route("/api/pro/notes", methods=["GET", "POST", "DELETE"])
def pro_notes():
    sid = get_sid()
    data = read_store()
    notes = data.get(sid, [])
    if not isinstance(notes, list):
        notes = []

    if request.method == "GET":
        return jsonify({"notes": notes[-100:]})

    if request.method == "POST":
        body = request.get_json(silent=True) or {}
        content = body.get("text", "")
        if not isinstance(content, str) or not content.strip():
            return jsonify({"error": "Note cannot be empty"}), 400
        if len(content) > 4000:
            return jsonify({"error": "Note is too long (maximum 4000 characters)"}), 400
        note = {
            "id": uuid.uuid4().hex,
            "text": content.strip(),
            "created": __import__("datetime").datetime.utcnow().isoformat() + "Z"
        }
        notes.append(note)
        data[sid] = notes[-100:]
        write_store(data)
        return jsonify({"saved": True, "note": note}), 201

    body = request.get_json(silent=True) or {}
    note_id = body.get("id", "")
    if not isinstance(note_id, str) or not note_id:
        return jsonify({"error": "Note ID required"}), 400
    updated = [n for n in notes if n.get("id") != note_id]
    data[sid] = updated
    write_store(data)
    return jsonify({"deleted": len(updated) != len(notes)})


# ROHIT MEMORY MANAGEMENT API
@professional_bp.route("/api/pro/memory", methods=["GET", "DELETE"])
def pro_memory():
    sid = get_sid()
    memory_file = Path(__file__).parent / "memory.json"
    profile_file = Path(__file__).parent / "profile.json"

    def read_json(path):
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError):
            return {}

    history_data = read_json(memory_file)
    profile_data = read_json(profile_file)
    profiles = profile_data.get("profiles", {})
    profile = profiles.get(sid, {}) if isinstance(profiles, dict) else {}

    if request.method == "GET":
        history = history_data.get(sid, [])
        if not isinstance(history, list):
            history = []
        return jsonify({
            "messages": history[-10:],
            "profile": {
                "name": profile.get("name", "") if isinstance(profile, dict) else "",
                "preferences": profile.get("preferences", []) if isinstance(profile, dict) else []
            }
        })

    history_data.pop(sid, None)
    temp = memory_file.with_suffix(".tmp")
    temp.write_text(json.dumps(history_data, ensure_ascii=False), encoding="utf-8")
    os.replace(temp, memory_file)

    # Clear this session's saved profile as well as conversation history.
    profile_file = Path("profile.json")
    if profile_file.exists():
        try:
            profiles = json.loads(profile_file.read_text())
            profiles.pop(sid, None)
            profile_file.write_text(json.dumps(profiles, ensure_ascii=False, indent=2))
        except Exception:
            pass
    return jsonify({"cleared": True})


# ROHIT_PHASE1_V2: per-session memory control
@professional_bp.route("/api/pro/memory/toggle", methods=["POST"])
def memory_toggle():
    from flask import request, jsonify, session
    data = request.get_json(silent=True) or {}
    enabled = data.get("enabled")
    if not isinstance(enabled, bool):
        return jsonify({"error": "enabled must be true or false"}), 400
    session["memory_enabled"] = enabled
    session.modified = True
    return jsonify({"ok": True, "enabled": enabled})
