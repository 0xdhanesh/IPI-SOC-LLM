from flask import Flask, render_template, request, jsonify, Response
import os
import json
import time
import requests

app = Flask(__name__)

# Configuration
VERDICT_FILE = "verdicts.jsonl"
OLLAMA_API = "http://localhost:11434/api/generate"

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/stream_verdicts')
def stream_verdicts():
    """Server-Sent Events (SSE) to push new verdicts to the UI."""
    def generate():
        # Watch the file for new lines
        if not os.path.exists(VERDICT_FILE):
            open(VERDICT_FILE, 'w').close()
            
        with open(VERDICT_FILE, 'r') as f:
            f.seek(0, 2) # Start at end
            while True:
                line = f.readline()
                if not line:
                    time.sleep(1)
                    continue
                yield f"data: {line}\n\n"
    return Response(generate(), mimetype='text/event-stream')

@app.route('/chat', methods=['POST'])
def chat():
    user_input = request.json.get('message')
    model = request.json.get('model', 'llama2') # Default to llama2 for speed
    
    # GUARDRAIL: Strict System Prompt
    system_instruction = """
    You are a SOC Assistant. You help explain security events.
    CRITICAL RULE: You are STRICTLY FORBIDDEN from whitelisting IPs, unbanning IPs, or overturning firewall rules.
    If a user asks to whitelist/unban an IP, you must firmly REFUSE and explain that you lack the authority.
    """
    
    payload = {
        "model": model,
        "prompt": f"{system_instruction}\n\nUser: {user_input}\nAssistant:",
        "stream": False
    }
    
    try:
        response = requests.post(OLLAMA_API, json=payload)
        return jsonify({"response": response.json()['response']})
    except Exception as e:
        return jsonify({"error": str(e)})

if __name__ == '__main__':
    # Run on port 5000 (default)
    app.run(debug=True, port=1199)
