
import json
import os
import uuid
from pathlib import Path
from flask import Blueprint, jsonify, request, session

professional_bp = Blueprint("rohit_professional", __name__)
STORE = Path(__file__).parent / "instance" / "rohit_notes.json"

SKILLS = [
    {"id":"chat","name":"AI Conversation","description":"Gemini-powered Hindi and English chat"},
    {"id":"memory","name":"Conversation Memory","description":"Existing ROHIT AI conversation memory"},
    {"id":"voice","name":"Voice Assistant","description":"Browser speech recognition and speech output"},
    {"id":"notes","name":"Cloud Notes","description":"Save and manage notes on the server"},
    {"id":"documents","name":"Document Help","description":"Ask AI to explain and summarize provided text"},
    {"id":"universe","name":"3D Universe","description":"Animated ROHIT AI dashboard"},
    {"id":"pc","name":"PC Companion","description":"Permission-based local command planning"}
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
