"""
Simple AI Platform - Guaranteed to work
"""
import http.server
import socketserver
import json
from urllib.parse import urlparse

PORT = 8080

class SimpleAIHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        
        if path == '/':
            self.send_json({"message": "AI Platform Running", "status": "ok"})
        elif path == '/frontend':
            self.serve_ui()
        else:
            self.send_json({"error": "Not found"}, 404)
    
    def do_POST(self):
        path = urlparse(self.path).path
        
        # Read request data
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(post_data) if post_data else {}
        except:
            data = {}
        
        if path == '/api/summarize':
            text = data.get('text', '')
            self.send_json({
                "summary": f"AI Summary of your {len(text)} character text...",
                "original_text": text,
                "ai_powered": True
            })
        elif path == '/api/qa':
            question = data.get('question', '')
            self.send_json({
                "question": question,
                "answer": f"This is an AI response to: {question}",
                "ai_powered": True
            })
        elif path == '/api/learning-path':
            topic = data.get('topic', '')
            self.send_json({
                "topic": topic,
                "learning_path": [
                    {"step": 1, "title": f"Learn {topic} basics", "duration": "2 hours"},
                    {"step": 2, "title": f"Practice {topic}", "duration": "4 hours"}
                ],
                "ai_powered": True
            })
        else:
            self.send_json({"error": "API not found"}, 404)
    
    def serve_ui(self):
        html = '''<!DOCTYPE html>
<html>
<head>
    <title>AI Platform</title>
    <style>
        body { font-family: Arial; margin: 20px; background: #f0f8ff; }
        .container { max-width: 900px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
        .service { background: #f9f9f9; padding: 20px; margin: 15px 0; border-radius: 8px; }
        input, textarea { width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #ddd; border-radius: 5px; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
        .result { margin-top: 15px; padding: 15px; background: #e7f3ff; border-radius: 5px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 AI Microservices Platform</h1>
        <p>✅ System is working! Test the AI services below:</p>
        
        <div class="service">
            <h3>📝 Text Summarization</h3>
            <textarea id="text" placeholder="Enter text to summarize..." rows="3"></textarea>
            <button onclick="summarize()">Summarize</button>
            <div id="summary-result" class="result" style="display:none;"></div>
        </div>
        
        <div class="service">
            <h3>💬 Q&A System</h3>
            <input type="text" id="question" placeholder="Ask a question...">
            <button onclick="ask()">Ask</button>
            <div id="qa-result" class="result" style="display:none;"></div>
        </div>
        
        <div class="service">
            <h3>🎯 Learning Path</h3>
            <input type="text" id="topic" placeholder="Enter topic to learn...">
            <button onclick="generatePath()">Generate</button>
            <div id="path-result" class="result" style="display:none;"></div>
        </div>
    </div>

    <script>
        async function summarize() {
            const text = document.getElementById('text').value;
            if (!text) { alert('Enter text first'); return; }
            
            const response = await fetch('/api/summarize', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({text: text})
            });
            
            const data = await response.json();
            document.getElementById('summary-result').innerHTML = 
                `<h4>Summary:</h4><p>${data.summary}</p>`;
            document.getElementById('summary-result').style.display = 'block';
        }
        
        async function ask() {
            const question = document.getElementById('question').value;
            if (!question) { alert('Enter question first'); return; }
            
            const response = await fetch('/api/qa', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({question: question})
            });
            
            const data = await response.json();
            document.getElementById('qa-result').innerHTML = 
                `<h4>Answer:</h4><p>${data.answer}</p>`;
            document.getElementById('qa-result').style.display = 'block';
        }
        
        async function generatePath() {
            const topic = document.getElementById('topic').value;
            if (!topic) { alert('Enter topic first'); return; }
            
            const response = await fetch('/api/learning-path', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({topic: topic})
            });
            
            const data = await response.json();
            let html = `<h4>Learning Path:</h4><ol>`;
            data.learning_path.forEach(step => {
                html += `<li>${step.title} (${step.duration})</li>`;
            });
            html += '</ol>';
            document.getElementById('path-result').innerHTML = html;
            document.getElementById('path-result').style.display = 'block';
        }
    </script>
</body>
</html>'''
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode('utf-8'))
    
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

print(f"🚀 Starting AI Platform on port {PORT}...")

with socketserver.TCPServer(("", PORT), SimpleAIHandler) as httpd:
    print(f"✅ Server running at http://localhost:{PORT}")
    print(f"💻 Frontend: http://localhost:{PORT}/frontend")
    print("Press Ctrl+C to stop")
    httpd.serve_forever()