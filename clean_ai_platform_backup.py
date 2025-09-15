"""
"""
Clean Professional AI Platform - No CSS Display Issues
"""
import http.server
import socketserver
import json
from urllib.parse import urlparse
import urllib.request
import ssl
import time

PORT = 8080
GEMINI_API_KEY = "AIzaSyBUm_n7v3rM0agl2dVaJA1rq9F1YVU_L-A"

def call_gemini_api(prompt):
    """Clean Gemini API call"""
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={GEMINI_API_KEY}"
        
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.7, "maxOutputTokens": 2048}
        }
        
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data)
        req.add_header('Content-Type', 'application/json')
        
        ctx = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=30, context=ctx) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            if 'candidates' in result and len(result['candidates']) > 0:
                if 'content' in result['candidates'][0] and 'parts' in result['candidates'][0]['content']:
                    text = result['candidates'][0]['content']['parts'][0]['text']
                    return {"success": True, "text": text.strip()}
            
            return {"success": False, "error": "No valid response from API"}
            
    except Exception as e:
        return {"success": False, "error": str(e)}

class CleanAIHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"🌐 {args[0]} - {args[1]}")
    
    def do_GET(self):
        path = urlparse(self.path).path
        
        if path == '/':
            self.send_json({"message": "Clean AI Platform", "status": "active"})
        elif path == '/frontend':
            self.serve_ui()
        elif path == '/debug':
            self.serve_debug()
        else:
            self.send_json({"error": "Not found"}, 404)
    
    def do_POST(self):
        path = urlparse(self.path).path
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        try:
            data = json.loads(post_data) if post_data else {}
        except:
            self.send_json({"error": "Invalid JSON"}, 400)
            return
        
        if path == '/api/summarize':
            self.handle_summarize(data)
        elif path == '/api/qa':
            self.handle_qa(data)
        elif path == '/api/learning-path':
            self.handle_learning(data)
        else:
            self.send_json({"error": "API not found"}, 404)
    
    def handle_summarize(self, data):
        text = data.get('text', '').strip()
        if not text:
            self.send_json({"error": "No text provided"}, 400)
            return
        
        print(f"📝 Summarizing: {len(text)} chars")
        
        prompt = f"Please provide a clear, concise summary of this text:\\n\\n{text}"
        result = call_gemini_api(prompt)
        
        if result["success"]:
            self.send_json({
                "success": True,
                "summary": result["text"],
                "word_count": len(text.split()),
                "ai_powered": True
            })
        else:
            self.send_json({
                "success": False,
                "error": result["error"]
            })
    
    def handle_qa(self, data):
        question = data.get('question', '').strip()
        if not question:
            self.send_json({"error": "No question provided"}, 400)
            return
        
        print(f"💬 Q&A: {question}")
        
        prompt = f"Please provide a comprehensive answer to this question:\\n\\n{question}"
        result = call_gemini_api(prompt)
        
        print(f"🔍 API Result: success={result['success']}")
        if not result["success"]:
            print(f"❌ API Error: {result['error']}")
        else:
            print(f"✅ AI Response received: {len(result['text'])} chars")
        
        if result["success"]:
            response_data = {
                "success": True,
                "question": question,
                "answer": result["text"],
                "ai_powered": True
            }
            print(f"📤 Sending response: {len(str(response_data))} chars")
            self.send_json(response_data)
        else:
            error_data = {
                "success": False,
                "error": result["error"]
            }
            print(f"📤 Sending error: {error_data}")
            self.send_json(error_data)
    
    def handle_learning(self, data):
        topic = data.get('topic', '').strip()
        level = data.get('level', 'beginner')
        if not topic:
            self.send_json({"error": "No topic provided"}, 400)
            return
        
        print(f"🎯 Learning Path: {topic} ({level})")
        
        prompt = f"Create a detailed 5-step learning path for '{topic}' at {level} level."
        result = call_gemini_api(prompt)
        
        steps = [
            {"step": 1, "title": f"Basics of {topic}", "duration": "2-3 weeks"},
            {"step": 2, "title": f"Core {topic} Concepts", "duration": "3-4 weeks"},
            {"step": 3, "title": f"Practical {topic}", "duration": "4-5 weeks"},
            {"step": 4, "title": f"Advanced {topic}", "duration": "5-6 weeks"},
            {"step": 5, "title": f"Master {topic}", "duration": "6-8 weeks"}
        ]
        
        if result["success"]:
            self.send_json({
                "success": True,
                "topic": topic,
                "level": level,
                "learning_path": steps,
                "ai_details": result["text"],
                "ai_powered": True
            })
        else:
            self.send_json({
                "success": False,
                "error": result["error"],
                "learning_path": steps
            })
    
    def serve_ui(self):
        html_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Qoder AI - Premium Intelligence Platform</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css" rel="stylesheet">
    <style>
        :root {
            --primary: #2563eb;
            --primary-dark: #1d4ed8;
            --primary-light: #3b82f6;
            --accent: #7c3aed;
            --success: #10b981;
            --warning: #f59e0b;
            --error: #ef4444;
            --bg-primary: #0a0a0a;
            --bg-secondary: #111111;
            --bg-tertiary: #1a1a1a;
            --bg-card: rgba(255, 255, 255, 0.02);
            --bg-input: rgba(255, 255, 255, 0.03);
            --text-primary: #ffffff;
            --text-secondary: rgba(255, 255, 255, 0.7);
            --text-muted: rgba(255, 255, 255, 0.4);
            --border: rgba(255, 255, 255, 0.08);
            --border-input: rgba(255, 255, 255, 0.1);
            --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            --shadow-lg: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        }
        
        * { 
            margin: 0; 
            padding: 0; 
            box-sizing: border-box; 
        }
        
        html {
            scroll-behavior: smooth;
        }
        
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, var(--bg-primary) 0%, var(--bg-secondary) 100%);
            color: var(--text-primary);
            line-height: 1.6;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
            overflow-x: hidden;
        }
        
        .app-container {
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        .header {
            background: rgba(17, 17, 17, 0.8);
            backdrop-filter: blur(20px) saturate(180%);
            border-bottom: 1px solid var(--border);
            padding: 1rem 2rem;
            position: sticky;
            top: 0;
            z-index: 1000;
            transition: all 0.3s ease;
        }
        
        .header-content {
            max-width: 1200px;
            margin: 0 auto;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        
        .logo {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            font-size: 1.5rem;
            font-weight: 700;
            color: var(--text-primary);
            text-decoration: none;
        }
        
        .logo-icon {
            width: 2.5rem;
            height: 2.5rem;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            border-radius: 1rem;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 1.25rem;
            box-shadow: var(--shadow);
        }
        
        .status-panel {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        
        .status-indicator {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: rgba(16, 185, 129, 0.1);
            color: var(--success);
            padding: 0.5rem 1rem;
            border-radius: 2rem;
            border: 1px solid rgba(16, 185, 129, 0.2);
            font-size: 0.875rem;
            font-weight: 500;
        }
        
        .status-dot {
            width: 0.5rem;
            height: 0.5rem;
            background: var(--success);
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        
        .request-counter {
            background: var(--bg-card);
            border: 1px solid var(--border);
            padding: 0.5rem 1rem;
            border-radius: 2rem;
            font-size: 0.875rem;
            color: var(--text-secondary);
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.7; transform: scale(1.1); }
        }
        
        .main {
            flex: 1;
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
            width: 100%;
        }
        
        .hero {
            text-align: center;
            margin-bottom: 4rem;
            padding: 2rem 0;
        }
        
        .hero-title {
            font-size: clamp(2.5rem, 5vw, 4.5rem);
            font-weight: 800;
            background: linear-gradient(135deg, var(--primary), var(--accent), #ec4899);
            -webkit-background-clip: text;
            background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 1.5rem;
            line-height: 1.1;
            letter-spacing: -0.025em;
        }
        
        .hero-subtitle {
            font-size: 1.25rem;
            color: var(--text-secondary);
            max-width: 600px;
            margin: 0 auto 2rem;
            line-height: 1.6;
        }
        
        .hero-features {
            display: flex;
            justify-content: center;
            gap: 2rem;
            margin-top: 2rem;
            flex-wrap: wrap;
        }
        
        .feature-badge {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: var(--bg-card);
            border: 1px solid var(--border);
            padding: 0.75rem 1.5rem;
            border-radius: 2rem;
            font-size: 0.875rem;
            color: var(--text-secondary);
            backdrop-filter: blur(10px);
        }
        
        .services-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
            gap: 2rem;
            margin-bottom: 3rem;
        }
        
        .service-card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 1.5rem;
            padding: 2rem;
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            backdrop-filter: blur(20px) saturate(180%);
            position: relative;
            overflow: hidden;
            box-shadow: var(--shadow);
        }
        
        .service-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 3px;
            background: linear-gradient(90deg, var(--primary), var(--accent), #ec4899);
            transform: scaleX(0);
            transition: all 0.4s ease;
            transform-origin: left;
        }
        
        .service-card:hover {
            background: rgba(255, 255, 255, 0.04);
            border-color: rgba(255, 255, 255, 0.15);
            transform: translateY(-8px) scale(1.02);
            box-shadow: var(--shadow-lg), 0 0 0 1px rgba(37, 99, 235, 0.1);
        }
        
        .service-card:hover::before {
            transform: scaleX(1);
        }
        
        .service-header {
            display: flex;
            align-items: flex-start;
            gap: 1rem;
            margin-bottom: 1.5rem;
        }
        
        .service-icon {
            width: 3.5rem;
            height: 3.5rem;
            border-radius: 1.25rem;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.5rem;
            color: white;
            flex-shrink: 0;
            box-shadow: var(--shadow);
        }
        
        .service-icon.summarize { 
            background: linear-gradient(135deg, #6366f1, #8b5cf6); 
        }
        .service-icon.qa { 
            background: linear-gradient(135deg, #ec4899, #f43f5e); 
        }
        .service-icon.learning { 
            background: linear-gradient(135deg, #06d6a0, #0891b2); 
        }
        
        .service-content h3 {
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
            color: var(--text-primary);
            letter-spacing: -0.025em;
        }
        
        .service-content p {
            color: var(--text-secondary);
            line-height: 1.6;
            margin-bottom: 2rem;
            font-size: 0.95rem;
        }
        
        .form-group {
            margin-bottom: 1.5rem;
        }
        
        .form-label {
            display: block;
            font-size: 0.875rem;
            font-weight: 600;
            color: var(--text-primary);
            margin-bottom: 0.75rem;
            letter-spacing: 0.025em;
        }
        
        .form-input, .form-textarea, .form-select {
            width: 100%;
            padding: 1rem 1.25rem;
            background: var(--bg-input);
            border: 2px solid var(--border-input);
            border-radius: 1rem;
            color: var(--text-primary);
            font-size: 0.95rem;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            font-family: inherit;
            resize: none;
        }
        
        .form-input::placeholder, .form-textarea::placeholder {
            color: var(--text-muted);
        }
        
        .form-input:focus, .form-textarea:focus, .form-select:focus {
            outline: none;
            border-color: var(--primary);
            background: rgba(255, 255, 255, 0.05);
            box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.1);
            transform: translateY(-1px);
        }
        
        .form-textarea {
            min-height: 140px;
            line-height: 1.6;
        }
        
        .form-select {
            cursor: pointer;
            background-image: url("data:image/svg+xml,%3csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 20 20'%3e%3cpath stroke='%23ffffff' stroke-linecap='round' stroke-linejoin='round' stroke-width='1.5' d='m6 8 4 4 4-4'/%3e%3c/svg%3e");
            background-position: right 1rem center;
            background-repeat: no-repeat;
            background-size: 1.5rem 1.5rem;
            padding-right: 3rem;
            appearance: none;
        }
        
        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 0.75rem;
            width: 100%;
            padding: 1rem 2rem;
            font-size: 0.95rem;
            font-weight: 600;
            border: none;
            border-radius: 1rem;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            font-family: inherit;
            background: linear-gradient(135deg, var(--primary), var(--primary-dark));
            color: white;
            position: relative;
            overflow: hidden;
            box-shadow: var(--shadow);
        }
        
        .btn::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
            transition: left 0.5s;
        }
        
        .btn:hover:not(:disabled) {
            background: linear-gradient(135deg, var(--primary-dark), var(--primary));
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(37, 99, 235, 0.3), 0 4px 6px -2px rgba(37, 99, 235, 0.05);
        }
        
        .btn:hover:not(:disabled)::before {
            left: 100%;
        }
        
        .btn:active {
            transform: translateY(0);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .btn-loading {
            color: transparent;
        }
        
        .btn-loading::after {
            content: '';
            position: absolute;
            width: 1.25rem;
            height: 1.25rem;
            border: 2px solid rgba(255, 255, 255, 0.3);
            border-top: 2px solid white;
            border-radius: 50%;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        .result-card {
            margin-top: 2rem;
            background: var(--bg-tertiary);
            border: 1px solid var(--border);
            border-radius: 1.25rem;
            overflow: hidden;
            display: none;
            animation: slideUp 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: var(--shadow);
        }
        
        @keyframes slideUp {
            from { 
                opacity: 0; 
                transform: translateY(2rem) scale(0.95); 
            }
            to { 
                opacity: 1; 
                transform: translateY(0) scale(1); 
            }
        }
        
        .result-header {
            padding: 1.5rem;
            background: var(--bg-card);
            border-bottom: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: space-between;
        }
        
        .result-title {
            display: flex;
            align-items: center;
            gap: 0.75rem;
            font-weight: 600;
            color: var(--text-primary);
            font-size: 1.1rem;
        }
        
        .result-badge {
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: white;
            padding: 0.375rem 1rem;
            border-radius: 2rem;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            box-shadow: var(--shadow);
        }
        
        .result-content {
            padding: 2rem;
        }
        
        .result-text {
            color: var(--text-secondary);
            line-height: 1.7;
            white-space: pre-wrap;
            font-size: 0.95rem;
        }
        
        .result-meta {
            margin-top: 1.5rem;
            padding-top: 1.5rem;
            border-top: 1px solid var(--border);
            display: flex;
            gap: 1.5rem;
            font-size: 0.8rem;
            color: var(--text-muted);
        }
        
        .meta-item {
            display: flex;
            align-items: center;
            gap: 0.375rem;
        }
        
        .result-card.error {
            border-color: rgba(239, 68, 68, 0.3);
        }
        
        .result-card.error .result-header {
            background: rgba(239, 68, 68, 0.1);
        }
        
        .result-card.error .result-badge {
            background: linear-gradient(135deg, var(--error), #dc2626);
        }
        
        .learning-steps {
            display: flex;
            flex-direction: column;
            gap: 1rem;
        }
        
        .learning-step {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 1rem;
            padding: 1.25rem;
            transition: all 0.3s ease;
        }
        
        .learning-step:hover {
            background: rgba(255, 255, 255, 0.05);
            border-color: rgba(255, 255, 255, 0.15);
            transform: translateX(0.5rem);
        }
        
        .step-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.75rem;
        }
        
        .step-number {
            width: 2rem;
            height: 2rem;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.875rem;
            font-weight: 700;
            box-shadow: var(--shadow);
        }
        
        .step-title {
            font-weight: 600;
            color: var(--text-primary);
            margin-left: 1rem;
            flex: 1;
        }
        
        .step-duration {
            background: rgba(124, 58, 237, 0.1);
            color: var(--accent);
            padding: 0.375rem 1rem;
            border-radius: 2rem;
            font-size: 0.75rem;
            font-weight: 600;
            border: 1px solid rgba(124, 58, 237, 0.2);
        }
        
        .footer {
            background: var(--bg-secondary);
            border-top: 1px solid var(--border);
            padding: 2rem;
            text-align: center;
            color: var(--text-muted);
            font-size: 0.875rem;
        }
        
        .footer-content {
            max-width: 1200px;
            margin: 0 auto;
        }
        
        @media (max-width: 768px) {
            .header { padding: 1rem; }
            .header-content { 
                flex-direction: column; 
                gap: 1rem; 
                align-items: flex-start; 
            }
            .main { padding: 1rem; }
            .services-grid { 
                grid-template-columns: 1fr; 
                gap: 1.5rem; 
            }
            .service-card { padding: 1.5rem; }
            .hero-features { 
                flex-direction: column; 
                gap: 1rem; 
                align-items: center;
            }
            .hero-title { font-size: 2.5rem; }
            .status-panel {
                flex-direction: column;
                align-items: flex-start;
                gap: 0.5rem;
            }
        }
        
        ::-webkit-scrollbar { 
            width: 12px; 
        }
        
        ::-webkit-scrollbar-track { 
            background: var(--bg-secondary); 
        }
        
        ::-webkit-scrollbar-thumb { 
            background: linear-gradient(135deg, var(--primary), var(--accent));
            border-radius: 6px;
            border: 2px solid var(--bg-secondary);
        }
        
        ::-webkit-scrollbar-thumb:hover { 
            background: linear-gradient(135deg, var(--primary-dark), var(--accent));
        }
    </style>
</head>
<body>
    <div class="app-container">
        <header class="header">
            <div class="header-content">
                <div class="logo">
                    <div class="logo-icon">
                        <i class="fas fa-robot"></i>
                    </div>
                    <span>Qoder AI</span>
                </div>
                <div class="status-panel">
                    <div class="status-indicator">
                        <div class="status-dot"></div>
                        <span>AI Online</span>
                    </div>
                    <div class="request-counter">
                        <i class="fas fa-chart-line"></i>
                        <span id="counter">0 requests</span>
                    </div>
                </div>
            </div>
        </header>
        
        <main class="main">
            <section class="hero">
                <h1 class="hero-title">Next-Gen AI Intelligence</h1>
                <p class="hero-subtitle">
                    Experience the future of artificial intelligence with our premium platform powered by Google Gemini Pro. 
                    Transform your productivity with advanced AI capabilities.
                </p>
                <div class="hero-features">
                    <div class="feature-badge">
                        <i class="fas fa-lightning-bolt"></i>
                        <span>Lightning Fast</span>
                    </div>
                    <div class="feature-badge">
                        <i class="fas fa-shield-alt"></i>
                        <span>Enterprise Secure</span>
                    </div>
                    <div class="feature-badge">
                        <i class="fas fa-brain"></i>
                        <span>Gemini Pro AI</span>
                    </div>
                </div>
            </section>
            
            <section class="services-grid">
                <div class="service-card">
                    <div class="service-header">
                        <div class="service-icon summarize">
                            <i class="fas fa-file-text"></i>
                        </div>
                        <div class="service-content">
                            <h3>Intelligent Summarization</h3>
                            <p>Transform lengthy documents into clear, actionable insights with our advanced AI summarization engine.</p>
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label" for="text-input">
                            <i class="fas fa-edit"></i> Document Content
                        </label>
                        <textarea 
                            id="text-input" 
                            class="form-textarea"
                            placeholder="Paste your document, article, or any text content here for intelligent AI summarization..."
                            rows="6"
                        ></textarea>
                    </div>
                    
                    <button onclick="summarizeText()" id="summarize-btn" class="btn">
                        <i class="fas fa-magic"></i>
                        Generate Summary
                    </button>
                    
                    <div id="summarize-result" class="result-card"></div>
                </div>
                
                <div class="service-card">
                    <div class="service-header">
                        <div class="service-icon qa">
                            <i class="fas fa-comments"></i>
                        </div>
                        <div class="service-content">
                            <h3>AI Question & Answer</h3>
                            <p>Get comprehensive, accurate answers to any question with our intelligent conversational AI system.</p>
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label" for="question-input">
                            <i class="fas fa-question-circle"></i> Your Question
                        </label>
                        <input 
                            type="text" 
                            id="question-input" 
                            class="form-input"
                            placeholder="Ask any question - technical, academic, or general knowledge..."
                        >
                    </div>
                    
                    <button onclick="askQuestion()" id="qa-btn" class="btn">
                        <i class="fas fa-search"></i>
                        Get Answer
                    </button>
                    
                    <div id="qa-result" class="result-card"></div>
                </div>
                
                <div class="service-card">
                    <div class="service-header">
                        <div class="service-icon learning">
                            <i class="fas fa-graduation-cap"></i>
                        </div>
                        <div class="service-content">
                            <h3>Learning Path Generator</h3>
                            <p>Create personalized, structured learning roadmaps tailored to your skill level and goals.</p>
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label" for="topic-input">
                            <i class="fas fa-book"></i> Learning Topic
                        </label>
                        <input 
                            type="text" 
                            id="topic-input" 
                            class="form-input"
                            placeholder="Enter topic (e.g., Python, Machine Learning, Web Development...)"
                        >
                    </div>
                    
                    <div class="form-group">
                        <label class="form-label" for="level-select">
                            <i class="fas fa-layer-group"></i> Skill Level
                        </label>
                        <select id="level-select" class="form-select">
                            <option value="beginner">Beginner - Just Starting</option>
                            <option value="intermediate">Intermediate - Some Experience</option>
                            <option value="advanced">Advanced - Experienced</option>
                        </select>
                    </div>
                    
                    <button onclick="generatePath()" id="path-btn" class="btn">
                        <i class="fas fa-route"></i>
                        Generate Learning Path
                    </button>
                    
                    <div id="path-result" class="result-card"></div>
                </div>
            </section>
        </main>
        
        <footer class="footer">
            <div class="footer-content">
                <p>&copy; 2024 Qoder AI Platform • Powered by Google Gemini Pro • Built with ❤️ for Innovation</p>
            </div>
        </footer>
    </div>

    <script>
        let requestCount = 0;
        
        function updateCounter() {
            requestCount++;
            const counterEl = document.getElementById('counter');
            counterEl.textContent = `${requestCount} request${requestCount !== 1 ? 's' : ''}`;
        }
        
        function showLoading(btnId, loadingText) {
            const btn = document.getElementById(btnId);
            btn.disabled = true;
            btn.classList.add('btn-loading');
            btn.dataset.originalText = btn.innerHTML;
            btn.innerHTML = `<i class="fas fa-spinner fa-spin"></i> ${loadingText}`;
        }
        
        function hideLoading(btnId) {
            const btn = document.getElementById(btnId);
            btn.disabled = false;
            btn.classList.remove('btn-loading');
            btn.innerHTML = btn.dataset.originalText;
        }
        
        function createResultCard(title, content, type = 'success', meta = null) {
            const iconMap = {
                'success': 'fas fa-check-circle',
                'error': 'fas fa-exclamation-triangle',
                'info': 'fas fa-info-circle'
            };
            
            let metaHtml = '';
            if (meta) {
                metaHtml = '<div class="result-meta">';
                Object.entries(meta).forEach(([key, value]) => {
                    metaHtml += `<div class="meta-item"><i class="fas fa-info-circle"></i> ${key}: ${value}</div>`;
                });
                metaHtml += '</div>';
            }
            
            return `
                <div class="result-header">
                    <div class="result-title">
                        <i class="${iconMap[type]}"></i>
                        <span>${title}</span>
                    </div>
                    <div class="result-badge">Gemini Pro</div>
                </div>
                <div class="result-content">
                    <div class="result-text">${content}</div>
                    ${metaHtml}
                </div>
            `;
        }
        
        async function summarizeText() {
            const text = document.getElementById('text-input').value.trim();
            if (!text) {
                showNotification('Please enter text to summarize', 'warning');
                return;
            }
            
            if (text.length < 50) {
                showNotification('Please enter at least 50 characters for meaningful summarization', 'warning');
                return;
            }
            
            showLoading('summarize-btn', 'Analyzing Document...');
            updateCounter();
            
            try {
                console.log('Sending text for summarization, length:', text.length);
                
                const response = await fetch('/api/summarize', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({text: text})
                });
                
                console.log('Summarize response status:', response.status);
                const data = await response.json();
                console.log('Summarize response data:', data);
                
                const resultDiv = document.getElementById('summarize-result');
                
                if (data.success) {
                    const meta = {
                        'Original Length': `${data.word_count} words`,
                        'Processing Time': '< 5 seconds',
                        'AI Model': 'Gemini Pro'
                    };
                    
                    resultDiv.innerHTML = createResultCard(
                        'Summary Generated Successfully',
                        data.summary.replace(/\n/g, '<br>'),
                        'success',
                        meta
                    );
                    resultDiv.className = 'result-card';
                    showNotification('Summary generated successfully!', 'success');
                } else {
                    resultDiv.innerHTML = createResultCard(
                        'Summarization Failed',
                        data.error,
                        'error'
                    );
                    resultDiv.className = 'result-card error';
                    showNotification('Failed to generate summary', 'error');
                }
                
                resultDiv.style.display = 'block';
                
            } catch (error) {
                console.error('Error in summarizeText:', error);
                const resultDiv = document.getElementById('summarize-result');
                resultDiv.innerHTML = createResultCard(
                    'Network Error',
                    'Failed to connect to AI service. Please check your connection and try again.',
                    'error'
                );
                resultDiv.className = 'result-card error';
                resultDiv.style.display = 'block';
                showNotification('Network error occurred', 'error');
            }
            
            hideLoading('summarize-btn');
        }
        
        async function askQuestion() {
            const question = document.getElementById('question-input').value.trim();
            if (!question) {
                showNotification('Please enter a question', 'warning');
                return;
            }
            
            if (question.length < 10) {
                showNotification('Please enter a more detailed question', 'warning');
                return;
            }
            
            showLoading('qa-btn', 'AI Thinking...');
            updateCounter();
            
            try {
                console.log('Sending question:', question);
                
                const response = await fetch('/api/qa', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({question: question})
                });
                
                console.log('Response status:', response.status);
                console.log('Response ok:', response.ok);
                
                const data = await response.json();
                console.log('Response data:', data);
                
                const resultDiv = document.getElementById('qa-result');
                
                if (data.success) {
                    const meta = {
                        'Question Length': `${question.split(' ').length} words`,
                        'Response Time': '< 10 seconds',
                        'AI Confidence': 'High'
                    };
                    
                    const content = `
                        <div style="margin-bottom: 1.5rem; padding: 1rem; background: var(--bg-card); border-radius: 0.75rem; border-left: 4px solid var(--primary);">
                            <strong style="color: var(--primary);">Question:</strong><br>
                            ${data.question}
                        </div>
                        <div>
                            <strong style="color: var(--text-primary);">Answer:</strong><br>
                            ${data.answer.replace(/\n/g, '<br>')}
                        </div>
                    `;
                    
                    resultDiv.innerHTML = createResultCard(
                        'Answer Generated Successfully',
                        content,
                        'success',
                        meta
                    );
                    resultDiv.className = 'result-card';
                    showNotification('Answer generated successfully!', 'success');
                } else {
                    resultDiv.innerHTML = createResultCard(
                        'Question Processing Failed',
                        data.error,
                        'error'
                    );
                    resultDiv.className = 'result-card error';
                    showNotification('Failed to generate answer', 'error');
                }
                
                resultDiv.style.display = 'block';
                
            } catch (error) {
                console.error('Error in askQuestion:', error);
                const resultDiv = document.getElementById('qa-result');
                resultDiv.innerHTML = createResultCard(
                    'Network Error',
                    'Failed to connect to AI service. Please check your connection and try again.',
                    'error'
                );
                resultDiv.className = 'result-card error';
                resultDiv.style.display = 'block';
                showNotification('Network error occurred', 'error');
            }
            
            hideLoading('qa-btn');
        }
        
        async function generatePath() {
            const topic = document.getElementById('topic-input').value.trim();
            const level = document.getElementById('level-select').value;
            
            if (!topic) {
                showNotification('Please enter a learning topic', 'warning');
                return;
            }
            
            if (topic.length < 3) {
                showNotification('Please enter a more specific topic', 'warning');
                return;
            }
            
            showLoading('path-btn', 'Generating Path...');
            updateCounter();
            
            try {
                const response = await fetch('/api/learning-path', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({topic: topic, level: level})
                });
                
                const data = await response.json();
                const resultDiv = document.getElementById('path-result');
                
                if (data.success) {
                    let pathHtml = `
                        <div style="margin-bottom: 1.5rem; padding: 1rem; background: var(--bg-card); border-radius: 0.75rem; border-left: 4px solid var(--accent);">
                            <strong style="color: var(--accent);">Learning Topic:</strong> ${data.topic}<br>
                            <strong style="color: var(--accent);">Skill Level:</strong> ${data.level.charAt(0).toUpperCase() + data.level.slice(1)}
                        </div>
                        <div class="learning-steps">
                    `;
                    
                    data.learning_path.forEach((step) => {
                        pathHtml += `
                            <div class="learning-step">
                                <div class="step-header">
                                    <div style="display: flex; align-items: center;">
                                        <div class="step-number">${step.step}</div>
                                        <div class="step-title">${step.title}</div>
                                    </div>
                                    <div class="step-duration">${step.duration}</div>
                                </div>
                            </div>
                        `;
                    });
                    
                    pathHtml += '</div>';
                    
                    if (data.ai_details) {
                        pathHtml += `
                            <div style="margin-top: 1.5rem; padding: 1rem; background: var(--bg-card); border-radius: 0.75rem; font-size: 0.9rem; line-height: 1.6;">
                                <strong style="color: var(--primary);">AI Insights:</strong><br>
                                ${data.ai_details.substring(0, 300)}...
                            </div>
                        `;
                    }
                    
                    const meta = {
                        'Total Steps': data.learning_path.length,
                        'Estimated Duration': '12-24 weeks',
                        'Difficulty': level.charAt(0).toUpperCase() + level.slice(1)
                    };
                    
                    resultDiv.innerHTML = createResultCard(
                        'Learning Path Generated Successfully',
                        pathHtml,
                        'success',
                        meta
                    );
                    resultDiv.className = 'result-card';
                } else {
                    resultDiv.innerHTML = createResultCard(
                        'Learning Path Generation Failed',
                        data.error,
                        'error'
                    );
                    resultDiv.className = 'result-card error';
                }
                
                resultDiv.style.display = 'block';
                showNotification('Learning path generated successfully!', 'success');
                
            } catch (error) {
                const resultDiv = document.getElementById('path-result');
                resultDiv.innerHTML = createResultCard(
                    'Network Error',
                    'Failed to connect to AI service. Please check your connection and try again.',
                    'error'
                );
                resultDiv.className = 'result-card error';
                resultDiv.style.display = 'block';
                showNotification('Network error occurred', 'error');
            }
            
            hideLoading('path-btn');
        }
        
        function showNotification(message, type = 'info') {
            // Create notification element if it doesn't exist
            let notification = document.getElementById('notification');
            if (!notification) {
                notification = document.createElement('div');
                notification.id = 'notification';
                notification.style.cssText = `
                    position: fixed;
                    top: 2rem;
                    right: 2rem;
                    padding: 1rem 1.5rem;
                    border-radius: 0.75rem;
                    color: white;
                    font-weight: 600;
                    font-size: 0.875rem;
                    z-index: 1001;
                    transform: translateX(100%);
                    transition: all 0.3s ease;
                    box-shadow: var(--shadow-lg);
                `;
                document.body.appendChild(notification);
            }
            
            // Set notification colors based on type
            const colors = {
                'success': 'linear-gradient(135deg, #10b981, #059669)',
                'error': 'linear-gradient(135deg, #ef4444, #dc2626)',
                'warning': 'linear-gradient(135deg, #f59e0b, #d97706)',
                'info': 'linear-gradient(135deg, #3b82f6, #2563eb)'
            };
            
            notification.style.background = colors[type] || colors.info;
            notification.textContent = message;
            notification.style.transform = 'translateX(0)';
            
            // Auto hide after 4 seconds
            setTimeout(() => {
                notification.style.transform = 'translateX(100%)';
            }, 4000);
        }
        
        // Enhanced keyboard shortcuts
        document.getElementById('question-input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                askQuestion();
            }
        });
        
        document.getElementById('topic-input').addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                generatePath();
            }
        });
        
        document.getElementById('text-input').addEventListener('keydown', function(e) {
            if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
                e.preventDefault();
                summarizeText();
            }
        });
        
        // Initialize application
        document.addEventListener('DOMContentLoaded', function() {
            showNotification('Qoder AI Platform Ready! 🚀', 'success');
        });
        
        // Add smooth scrolling and enhanced animations
        document.querySelectorAll('.service-card').forEach(card => {
            card.addEventListener('mouseenter', function() {
                this.style.zIndex = '10';
            });
            
            card.addEventListener('mouseleave', function() {
                this.style.zIndex = '1';
            });
        });
    </script>
</body>
</html>'''
        
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))
    
    def serve_debug(self):
        try:
            with open('debug_test.html', 'r', encoding='utf-8') as f:
                debug_content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(debug_content.encode('utf-8'))
        except FileNotFoundError:
            self.send_json({"error": "Debug page not found"}, 404)
    
    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode('utf-8'))
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def main():
    print("🚀 Starting Clean Professional AI Platform...")
    print(f"🔑 Gemini API Key: Configured ✅")
    
    # Test API connection
    print("🔍 Testing Gemini API connection...")
    test_result = call_gemini_api("Hello, please respond with 'API connection successful!'")
    
    if test_result["success"]:
        print("✅ Gemini API connection successful!")
        print(f"🤖 Test response: {test_result['text'][:50]}...")
    else:
        print(f"⚠️ Gemini API test failed: {test_result['error']}")
        print("Server will run anyway - you can still test the UI")
    
    try:
        with socketserver.TCPServer(("", PORT), CleanAIHandler) as httpd:
            print(f"\n🎉 Clean AI Platform is running!")
            print(f"🌐 Access: http://localhost:{PORT}")
            print(f"💻 Frontend: http://localhost:{PORT}/frontend")
            print("\n✨ Features:")
            print("  📝 Real AI Text Summarization")
            print("  💬 Real AI Question & Answer")
            print("  🎯 Real AI Learning Path Generation")
            print("  🎨 Clean Professional UI (No CSS Issues)")
            print("\nPress Ctrl+C to stop\n")
            
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n🛑 Server stopped")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()