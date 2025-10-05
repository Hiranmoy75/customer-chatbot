# app.py
from flask import Flask, render_template, request, jsonify
from rulebot import get_response_rule
from nlpbot import NLPBot
import os

app = Flask(__name__)
nlp = NLPBot()  # will train if model not found

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    msg = data.get("message", "")
    mode = data.get("mode", "nlp")  # 'nlp' or 'rule'

    # 1) rule mode
    if mode == "rule":
        reply = get_response_rule(msg)
        return jsonify({"reply": reply})

    # 2) nlp mode: try NLP model first, fallback to rule bot if low confidence
    reply, conf = nlp.predict(msg)
    if reply is None:
        # fallback
        reply = get_response_rule(msg)
        return jsonify({"reply": reply, "confidence": conf, "fallback": True})
    return jsonify({"reply": reply, "confidence": conf, "fallback": False})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, port=port)
