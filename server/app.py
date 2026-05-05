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
<html>
<head>
  <title>Voice AI</title>
</head>
<body>
  <h2>Tap and Speak</h2>
  <button onclick="startListening()">🎤 Speak</button>
  <p id="text"></p>
  <p id="reply"></p>

<script>
function startListening() {
  const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
  recognition.lang = 'en-US';

  recognition.onresult = function(event) {
    const text = event.results[0][0].transcript;
    document.getElementById("text").innerText = "You: " + text;

    fetch('/ask', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({text: text})
    })
    .then(res => res.json())
    .then(data => {
      document.getElementById("reply").innerText = "AI: " + data.reply;
    });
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