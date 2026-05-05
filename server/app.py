from flask import Flask, request, jsonify, render_template_string
from groq import Groq

from prompt import prompt

app = Flask(__name__)
client = Groq()

# Store latest reply for Pico
latest_reply = "listening"

# base information
info = prompt

# Simple voice webpage
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Voice AI</title>

<style>
body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto;
    background: #0f172a;
    color: #e2e8f0;
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
}

.container {
    width: 90%;
    max-width: 500px;
    text-align: center;
}

h1 {
    font-size: 24px;
    margin-bottom: 20px;
}

.card {
    background: #1e293b;
    padding: 20px;
    border-radius: 16px;
    box-shadow: 0 10px 25px rgba(0,0,0,0.4);
}

button {
    width: 100%;
    padding: 16px;
    border: none;
    border-radius: 12px;
    font-size: 18px;
    background: #3b82f6;
    color: white;
    cursor: pointer;
    transition: 0.2s;
}

button:hover {
    background: #2563eb;
}

button:active {
    transform: scale(0.98);
}

.status {
    margin-top: 15px;
    font-size: 14px;
    color: #94a3b8;
}

.text-box {
    margin-top: 15px;
    padding: 12px;
    border-radius: 10px;
    background: #0f172a;
    text-align: left;
    min-height: 40px;
    word-wrap: break-word;
}

.user {
    color: #38bdf8;
}

.ai {
    color: #22c55e;
}

@media (max-width: 500px) {
    h1 {
        font-size: 20px;
    }
    button {
        font-size: 16px;
    }
}
</style>
</head>

<body>

<div class="container">
    <h1>Voice AI Assistant</h1>

    <div class="card">
        <button onclick="startListening()">🎤 Tap to Speak</button>

        <div class="status" id="status">Idle</div>

        <div class="text-box user" id="text">You: ...</div>
        <div class="text-box ai" id="reply">AI: ...</div>
    </div>
</div>

<script>
function startListening() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

    if (!SpeechRecognition) {
        alert("Speech recognition not supported");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'en-US';

    const status = document.getElementById("status");
    status.innerText = "Listening...";

    recognition.onresult = function(event) {
        const text = event.results[0][0].transcript;
        document.getElementById("text").innerText = "You: " + text;

        status.innerText = "Processing...";

        fetch('/ask', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({text: text})
        })
        .then(res => res.json())
        .then(data => {
            document.getElementById("reply").innerText = "AI: " + data.reply;
            status.innerText = "Done";
        })
        .catch(() => {
            status.innerText = "Error";
        });
    };

    recognition.onerror = function() {
        status.innerText = "Error";
    };

    recognition.start();
}
</script>

</body>
</html>
"""
# Serve webpage
@app.route("/")
def home():
    return render_template_string(HTML)


# Handle AI request
@app.route("/ask", methods=["POST"])
def ask():
    global latest_reply

    try:
        user_text = request.json.get("text", "")

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": info+ user_text + " answer in mid sized answers"}],
            max_completion_tokens=200,
            stream=False
        )

        latest_reply = completion.choices[0].message.content

        return jsonify({"reply": latest_reply})

    except Exception as e:
        latest_reply = "Error occurred"
        return jsonify({"error": str(e)})


# Pico fetches this
@app.route("/latest", methods=["GET"])
def latest():
    return jsonify({"reply": latest_reply})


# Run server
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)