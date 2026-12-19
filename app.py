






from flask import Flask, request, jsonify, render_template_string, session
from datetime import datetime
import json
import ast
import operator
import re
import os
import uuid
from google import genai

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "local-development-secret-change-me")
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def load_memory(session_id):
    try:
        with open("memory.json", "r") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return []
        return data.get(session_id, [])
    except:
        return []

def save_memory(session_id, history):
    try:
        with open("memory.json", "r") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            data = {}
    except:
        data = {}

    data[session_id] = history[-10:]

    with open("memory.json", "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_name():
    try:
        with open("profile.json", "r") as f:
            return json.load(f).get("name", "")
    except:
        return ""

def save_name(name):
    with open("profile.json", "w") as f:
        json.dump({"name": name}, f)

def calculate(expression):
    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def solve(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in operations:
            return operations[type(node.op)](
                solve(node.left), solve(node.right)
            )
        if isinstance(node, ast.UnaryOp) and type(node.op) in operations:
            return operations[type(node.op)](solve(node.operand))
        raise ValueError("Invalid calculation")

    tree = ast.parse(expression, mode="eval")
    return solve(tree.body)

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ROHIT AI</title>
<style>
body {
background:#071426;
color:white;
font-family:Arial;
text-align:center;
padding:20px;
}
h1 {color:#00d9ff;}
.box {
background:#102b46;
padding:20px;
border-radius:18px;
margin-top:25px;
}
button {
background:#00bfff;
color:#001525;
border:0;
padding:14px;
margin:6px;
border-radius:10px;
font-size:16px;
}
input {
padding:13px;
width:85%;
border-radius:10px;
border:0;
}
#answer {margin-top:20px;line-height:1.6;}
</style>
</head>
<body>
<h1>ROHIT AI</h1>
<p>Your Personal Voice Assistant</p>
<div class="box">
<input id="question" placeholder="Ask me anything...">
<br><br>
<button onclick="ask()">Ask</button>
<button onclick="listen()">🎤 Speak</button>
<button onclick="speakAnswer()">🔊 Speak Answer</button>
<div id="answer">Namaste! Main ROHIT AI hoon.</div>
</div>
<script>
let lastAnswer = "";

async function ask() {
    let q = document.getElementById("question").value;
    if(!q.trim()) return;
    document.getElementById("answer").innerText = "Thinking...";
    let response = await fetch("/ask", {
        method:"POST",
        headers:{"Content-Type":"application/json"},
        body:JSON.stringify({question:q})
    });
    let data = await response.json();
    lastAnswer = data.answer;
    document.getElementById("answer").innerText = lastAnswer;
}

function listen() {
    let Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
    if(!Speech) {
        alert("Voice recognition is not supported.");
        return;
    }
    let rec = new Speech();
    rec.lang = "hi-IN";
    rec.onresult = function(e) {
        document.getElementById("question").value =
        e.results[0][0].transcript;
        ask();
    };
    rec.start();
}

function speakAnswer() {
    if(!lastAnswer) return;
    let speech = new SpeechSynthesisUtterance(lastAnswer);
    speech.lang = "hi-IN";
    speechSynthesis.speak(speech);
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    with open("dashboard.html", "r", encoding="utf-8") as f:
        return f.read()
@app.route("/ask", methods=["POST"])
def ask():
    q = request.json.get("question", "").strip()
    low = q.lower()
    answer = ""

    match = re.search(
        r"(?:my name is|mera naam)\s+([a-zA-Z]+)(?:\s+hai)?[.!?]?$",
        q, re.IGNORECASE
    )

    if match and match.group(1).lower() in {"kya", "what", "who"}:
        match = None

    if match:
        name = match.group(1)
        save_name(name)
        answer = "Nice to meet you, " + name + "! Main tumhara naam yaad rakhunga."

    elif "my name" in low or "mera naam" in low or "मेरा नाम" in q:
        name = get_name()
        answer = "Tumhara naam " + name + " hai." if name else "Abhi mujhe tumhara naam nahi pata. Mera naam Rohit AI hai."

    elif "time" in low or "समय" in q:
        answer = "Abhi samay hai " + datetime.now().strftime("%I:%M %p")

    elif "date" in low or "तारीख" in q:
        answer = "Aaj ki date hai " + datetime.now().strftime("%d-%m-%Y")

    elif re.fullmatch(r"[0-9+\-*/().\s]+", q):
        try:
            result = calculate(q)
            answer = "Answer: " + str(result)
        except:
            answer = "Calculation sahi format mein likho, jaise 25+10."
    elif re.search(r"\b(?:hello|hi)\b", low) or "नमस्ते" in q or "नमस्कार" in q:
        answer = "Namaste! Main ROHIT AI hoon. Aapki kya madad kar sakta hoon?"

    elif "help" in low or "मदद" in q:
        answer = "Mujhse naam, date, time aur calculation pooch sakte ho."

    else:
        try:
            if "session_id" not in session:
                session["session_id"] = str(uuid.uuid4())

            session_id = session["session_id"]
            history = load_memory(session_id)
            history.append({"role": "user", "text": q})

            conversation = "\n".join(
                item["role"] + ": " + item["text"]
                for item in history
            )

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=(
                "You are ROHIT AI, a helpful, friendly and intelligent AI assistant. "
                "You are an AI, not a human. Be warm and respectful without claiming "
                "to have real human feelings or experiences. "
                "Reply in simple Hindi or English, matching the user's language. "
                "Understand the full recent conversation before answering. "
                "Use earlier messages to understand follow-up questions and references. "
                "Avoid repeating information unnecessarily. "
                "Give clear, direct and useful answers. "
                "For difficult topics, explain step by step using beginner-friendly words. "
                "Use examples when they make an explanation easier. "
                "If the request is unclear and clarification is essential, ask one short question. "
                "Be honest when you are unsure or lack information. "
                "Never pretend that you searched the internet, used an app, changed a file, "
                "or completed an action unless that action actually happened. "
                "Respect privacy. Never ask the user to share passwords, API keys, "
                "or other secret credentials. "
                "Notice emotional cues carefully, but never assume or diagnose the user's emotions. "
                "If the user seems upset, respond calmly and kindly. "
                "Keep responses focused and avoid unnecessary complexity. "
                "Use the conversation context below:\\n" + conversation
            )
            )
            answer = response.text or "Mujhe jawab nahi mila."

            history.append({"role": "assistant", "text": answer})
            save_memory(session_id, history)
        except Exception as e:
            app.logger.exception("Gemini request failed")
            answer = "Gemini Error: " + str(e)
    return jsonify({"answer": answer})


@app.route("/your-world", methods=["POST"])
def your_world():
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=(
                "You are ROHIT AI. Create exactly 3 useful daily updates "
                "in simple Hindi. Include one Civil Engineering study tip, "
                "one technology learning fact, and one positive goal reminder. "
                "Keep each update short. Do not invent breaking news."
            )
        )
        return jsonify({"updates": response.text or "Updates unavailable."})
    except Exception:
        app.logger.exception("Your World request failed")
        return jsonify({"updates": "Updates abhi load nahi ho paaye."}), 500
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
