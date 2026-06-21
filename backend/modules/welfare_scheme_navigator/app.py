from flask import Flask, request, jsonify, render_template_string
from query import ask

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Welfare Scheme Navigator</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Segoe UI', sans-serif;
      background: #0f172a;
      color: #e2e8f0;
      height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
    }

    .chat-wrapper {
      width: 100%;
      max-width: 780px;
      height: 92vh;
      display: flex;
      flex-direction: column;
      background: #1e293b;
      border-radius: 16px;
      overflow: hidden;
      box-shadow: 0 25px 60px rgba(0,0,0,0.5);
    }

    .chat-header {
      background: linear-gradient(135deg, #6366f1, #8b5cf6);
      padding: 18px 24px;
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .chat-header .icon {
      font-size: 28px;
    }

    .chat-header h1 {
      font-size: 18px;
      font-weight: 600;
    }

    .chat-header p {
      font-size: 12px;
      opacity: 0.8;
    }

    .chat-messages {
      flex: 1;
      overflow-y: auto;
      padding: 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      scroll-behavior: smooth;
    }

    .chat-messages::-webkit-scrollbar { width: 6px; }
    .chat-messages::-webkit-scrollbar-track { background: transparent; }
    .chat-messages::-webkit-scrollbar-thumb { background: #334155; border-radius: 3px; }

    .message {
      display: flex;
      gap: 10px;
      max-width: 85%;
      animation: fadeIn 0.3s ease;
    }

    @keyframes fadeIn { from { opacity: 0; transform: translateY(8px); } to { opacity: 1; transform: translateY(0); } }

    .message.user  { align-self: flex-end; flex-direction: row-reverse; }
    .message.bot   { align-self: flex-start; }

    .avatar {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 16px;
      flex-shrink: 0;
    }

    .message.user .avatar  { background: #6366f1; }
    .message.bot  .avatar  { background: #334155; }

    .bubble {
      padding: 12px 16px;
      border-radius: 16px;
      font-size: 14px;
      line-height: 1.6;
      white-space: pre-wrap;
    }

    .message.user .bubble {
      background: #6366f1;
      color: #fff;
      border-bottom-right-radius: 4px;
    }

    .message.bot .bubble {
      background: #334155;
      color: #e2e8f0;
      border-bottom-left-radius: 4px;
    }

    .typing .bubble {
      display: flex;
      gap: 5px;
      align-items: center;
      padding: 14px 18px;
    }

    .dot {
      width: 8px; height: 8px;
      background: #94a3b8;
      border-radius: 50%;
      animation: bounce 1.2s infinite;
    }
    .dot:nth-child(2) { animation-delay: 0.2s; }
    .dot:nth-child(3) { animation-delay: 0.4s; }

    @keyframes bounce {
      0%, 80%, 100% { transform: translateY(0); }
      40%           { transform: translateY(-6px); }
    }

    .chat-input-area {
      padding: 16px 24px;
      background: #1e293b;
      border-top: 1px solid #334155;
      display: flex;
      gap: 10px;
    }

    .chat-input-area input {
      flex: 1;
      background: #0f172a;
      border: 1px solid #334155;
      color: #e2e8f0;
      padding: 12px 16px;
      border-radius: 10px;
      font-size: 14px;
      outline: none;
      transition: border-color 0.2s;
    }

    .chat-input-area input:focus { border-color: #6366f1; }
    .chat-input-area input::placeholder { color: #64748b; }

    .send-btn {
      background: #6366f1;
      color: white;
      border: none;
      padding: 12px 20px;
      border-radius: 10px;
      cursor: pointer;
      font-size: 18px;
      transition: background 0.2s, transform 0.1s;
    }

    .send-btn:hover   { background: #4f46e5; }
    .send-btn:active  { transform: scale(0.96); }
    .send-btn:disabled { background: #334155; cursor: not-allowed; }

    .suggestions {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding: 0 24px 16px;
    }

    .suggestion-chip {
      background: #1e3a5f;
      border: 1px solid #3b82f6;
      color: #93c5fd;
      padding: 6px 14px;
      border-radius: 20px;
      font-size: 12px;
      cursor: pointer;
      transition: background 0.2s;
    }

    .suggestion-chip:hover { background: #1d4ed8; color: #fff; }
  </style>
</head>
<body>
  <div class="chat-wrapper">

    <div class="chat-header">
      <div class="icon">🎓</div>
      <div>
        <h1>Welfare Scheme Navigator</h1>
        <p>Ask me about student welfare schemes in India</p>
      </div>
    </div>

    <div class="chat-messages" id="messages">
      <div class="message bot">
        <div class="avatar">🤖</div>
        <div class="bubble">Hello! I can help you find information about student welfare schemes in India. What would you like to know?</div>
      </div>
    </div>

    <div class="suggestions" id="suggestions">
      <span class="suggestion-chip" onclick="sendSuggestion(this)">What scholarships are available for SC students?</span>
      <span class="suggestion-chip" onclick="sendSuggestion(this)">How to apply for NSP scholarship?</span>
      <span class="suggestion-chip" onclick="sendSuggestion(this)">Schemes for girl students</span>
      <span class="suggestion-chip" onclick="sendSuggestion(this)">Merit-based scholarships</span>
    </div>

    <div class="chat-input-area">
      <input type="text" id="userInput" placeholder="Ask about welfare schemes..." onkeydown="if(event.key==='Enter') sendMessage()" />
      <button class="send-btn" id="sendBtn" onclick="sendMessage()">➤</button>
    </div>

  </div>

  <script>
    let chatHistory = [];

    function addMessage(role, text) {
      const box = document.getElementById('messages');
      const div = document.createElement('div');
      div.className = `message ${role}`;
      div.innerHTML = `
        <div class="avatar">${role === 'user' ? '🧑' : '🤖'}</div>
        <div class="bubble">${text.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</div>
      `;
      box.appendChild(div);
      box.scrollTop = box.scrollHeight;
      return div;
    }

    function showTyping() {
      const box = document.getElementById('messages');
      const div = document.createElement('div');
      div.className = 'message bot typing';
      div.id = 'typing';
      div.innerHTML = `<div class="avatar">🤖</div><div class="bubble"><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>`;
      box.appendChild(div);
      box.scrollTop = box.scrollHeight;
    }

    function removeTyping() {
      const t = document.getElementById('typing');
      if (t) t.remove();
    }

    function sendSuggestion(el) {
      document.getElementById('userInput').value = el.textContent;
      document.getElementById('suggestions').style.display = 'none';
      sendMessage();
    }

    async function sendMessage() {
      const input = document.getElementById('userInput');
      const btn   = document.getElementById('sendBtn');
      const text  = input.value.trim();
      if (!text) return;

      document.getElementById('suggestions').style.display = 'none';
      input.value = '';
      btn.disabled = true;

      addMessage('user', text);
      showTyping();

      try {
        const res = await fetch('/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: text, history: chatHistory })
        });
        const data = await res.json();
        removeTyping();

        if (data.error) {
          addMessage('bot', '⚠️ Error: ' + data.error);
        } else {
          addMessage('bot', data.reply);
          chatHistory.push({ role: 'user',      content: text });
          chatHistory.push({ role: 'assistant', content: data.reply });
        }
      } catch (err) {
        removeTyping();
        addMessage('bot', '⚠️ Could not reach the server. Make sure Flask is running.');
      }

      btn.disabled = false;
      input.focus();
    }
  </script>
</body>
</html>
"""

chat_history = []

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    question = data.get("message", "").strip()
    history  = data.get("history", [])

    if not question:
        return jsonify({"error": "Empty message"}), 400

    try:
        reply = ask(question, history)
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("Starting Welfare Scheme Navigator...")
    print("Open http://localhost:5000 in your browser\n")
    app.run(debug=False, port=5000)
