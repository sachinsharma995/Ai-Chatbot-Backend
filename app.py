# app.py - Simple Python Flask Backend for Chatbot

import os
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json

# Initialize Flask App
app = Flask(__name__)
CORS(app)

# --- Configuration ---
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "AIzaSyARpVH-sfTbWu_I7kltvNlDJDdr66T9dZo")
GEMINI_MODEL_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"gemini-2.5-flash-preview-09-2025:generateContent?key={GEMINI_API_KEY}"
)

SYSTEM_INSTRUCTION = (
    "You are a friendly and helpful AI Assistant. "
    "Respond directly and concisely in 2–3 sentences."
)

# ----------------------------------------
#   MAIN CHAT ROUTE (GET + POST FIXED)
# ----------------------------------------
@app.route('/chat', methods=['GET', 'POST'])
def chat():
    
    # ---------- GET REQUEST (IMPORTANT FIX) ----------
    # Render cold start / mobile browser first request = GET
    if request.method == "GET":
        return jsonify({"status": "Server is alive"}), 200

    # ---------- POST REQUEST (ACTUAL CHAT) ----------
    data = request.json
    user_message = data.get('message')
    chat_history = data.get('history', [])

    if not user_message:
        return jsonify({"error": "No message provided"}), 400

    # Update chat history
    chat_history.append({"role": "user", "parts": [{"text": user_message}]})

    # Payload for Gemini API
    gemini_payload = {
        "contents": chat_history,
        "systemInstruction": {
            "parts": [{"text": SYSTEM_INSTRUCTION}]
        }
    }

    try:
        response = requests.post(
            GEMINI_MODEL_URL,
            headers={'Content-Type': 'application/json'},
            data=json.dumps(gemini_payload)
        )
        response.raise_for_status()

        gemini_result = response.json()

        # Parse response safely
        bot_text = (
            gemini_result.get('candidates', [{}])[0]
            .get('content', {})
            .get('parts', [{}])[0]
            .get('text', "I couldn't understand the response.")
        )

        return jsonify({"response": bot_text}), 200

    except requests.exceptions.RequestException as e:
        print("Gemini API Error:", e)
        return jsonify({"error": "Failed to communicate with AI model."}), 500

    except Exception as e:
        print("Unexpected Error:", e)
        return jsonify({"error": "An unexpected server error occurred."}), 500


# Start Flask server (local development only)
if __name__ == '__main__':
    print("Flask server running on http://127.0.0.1:5000/chat")
    app.run(debug=True, port=5000)
