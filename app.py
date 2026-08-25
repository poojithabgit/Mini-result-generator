from flask import Flask, request, jsonify, render_template_string, send_from_directory
import os
import numpy as np
import pandas as pd
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configure SQLite Database locally in the project directory
db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'vtu_results.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Model for Student Results
class StudentResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll = db.Column(db.String(50), nullable=False)
    math = db.Column(db.Integer, nullable=False)
    ddco = db.Column(db.Integer, nullable=False)
    os = db.Column(db.Integer, nullable=False)
    ds = db.Column(db.Integer, nullable=False)
    python = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    percentage = db.Column(db.Float, nullable=False)
    grade = db.Column(db.String(10), nullable=False)
    overall_status = db.Column(db.String(10), nullable=False) # PASS or FAIL

# Create tables if they do not exist
with app.app_context():
    db.create_all()

# Route to serve the VTU logo locally to avoid hotlinking / CORS issues in the browser
@app.route("/vtu_logo.png")
def get_vtu_logo():
    return send_from_directory(os.path.abspath(os.path.dirname(__file__)), "vtu_logo.png")

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VTU Result Portal & History Dashboard</title>
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');
        
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        body {
            font-family: 'Inter', sans-serif;
            background-color: #f8fafc;
            color: #1e293b;
            min-height: 100vh;
            padding: 20px;
            background-image: radial-gradient(circle at 50% 50%, #ffffff 0%, #f1f5f9 100%);
        }
        .app-container {
            max-width: 1200px;
            margin: 0 auto;
            padding-bottom: 60px;
        }
        .app-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 20px 0;
            border-bottom: 1px solid #e2e8f0;
            margin-bottom: 30px;
        }
        .logo-area {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .logo-icon {
            font-size: 32px;
        }
        .logo-title {
            font-family: 'Outfit', sans-serif;
            font-size: 24px;
            font-weight: 800;
            background: linear-gradient(135deg, #1e3a8a, #3b82f6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .nav-tabs {
            display: flex;
            gap: 10px;
        }
        .nav-tab {
            background: transparent;
            border: none;
            color: #64748b;
            padding: 10px 20px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            border-radius: 8px;
            transition: all 0.3s ease;
            border: 1px solid transparent;
        }
        .nav-tab:hover {
            color: #1e293b;
            background: #f1f5f9;
        }
        .nav-tab.active {
            color: #1e40af;
            background: #eff6ff;
            border: 1px solid #bfdbfe;
        }
        .main-content {
            position: relative;
        }
        .tab-pane {
            display: none;
        }
        .tab-pane.active {
            display: block;
            animation: fadeIn 0.4s ease;
        }
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(12px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .grid-layout {
            display: grid;
            grid-template-columns: 1fr 1.2fr;
            gap: 30px;
        }
        @media (max-width: 950px) {
            .grid-layout {
                grid-template-columns: 1fr;
            }
        }
        .card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 16px;
            padding: 30px;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.05);
            color: #1e293b;
        }
        h2 {
            font-family: 'Outfit', sans-serif;
            font-size: 22px;
            color: #0f172a;
            margin-bottom: 20px;
            font-weight: 700;
        }
        .form-group {
            margin-bottom: 18px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }
        .form-group label {
            font-size: 12px;
            font-weight: 700;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .form-group input {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            padding: 12px 16px;
            color: #0f172a;
            font-family: 'Inter', sans-serif;
            font-size: 14px;
            outline: none;
            transition: all 0.3s ease;
        }
        .form-group input:focus {
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
        }
        .separator {
            font-size: 11px;
            font-weight: 800;
            color: #2563eb;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            margin: 25px 0 15px 0;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .separator::after {
            content: "";
            flex: 1;
            height: 1px;
            background: #e2e8f0;
        }
        .marks-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-bottom: 20px;
        }
        .btn {
            border: none;
            border-radius: 8px;
            padding: 14px 28px;
            font-family: 'Inter', sans-serif;
            font-weight: 700;
            font-size: 15px;
            cursor: pointer;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            display: inline-flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            width: 100%;
        }
        .btn-primary {
            background: linear-gradient(135deg, #1e40af, #3b82f6);
            color: white;
            box-shadow: 0 4px 14px rgba(59, 130, 246, 0.2);
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(59, 130, 246, 0.35);
            background: linear-gradient(135deg, #1e3a8a, #2563eb);
        }
        .btn-secondary {
            background: #f8fafc;
            color: #1e293b;
            border: 1px solid #cbd5e1;
        }
        .btn-secondary:hover {
            background: #f1f5f9;
            color: #0f172a;
        }
        .card-empty-state {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            padding: 120px 20px;
            text-align: center;
            color: #94a3b8;
        }
        .empty-icon {
            font-size: 54px;
            margin-bottom: 18px;
            opacity: 0.5;
        }
        .result-card {
            background: #ffffff;
            border: 1.5px dashed #bfdbfe;
            min-height: 520px;
            display: flex;
            flex-direction: column;
            justify-content: flex-start;
            position: relative;
            overflow: hidden;
            color: #1e293b;
        }
        .result-card.loaded {
            border-style: solid;
            border-color: #cbd5e1;
            background: #ffffff;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.06);
        }
        
        /* Premium Background watermark of VTU Logo on Light/White theme */
        .result-card::before {
            content: "";
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            width: 290px;
            height: 290px;
            background-image: url('/vtu_logo.png');
            background-repeat: no-repeat;
            background-position: center;
            background-size: contain;
            opacity: 0.1; /* Highly visible directly on white page background */
            z-index: 0;
            pointer-events: none;
            display: none;
        }
        .result-card.loaded::before {
            display: block;
        }
        
        .result-card > * {
            position: relative;
            z-index: 1;
        }
        
        .result-header {
            display: flex;
            align-items: center;
            gap: 15px;
            border-bottom: 2px solid #cbd5e1;
            padding-bottom: 15px;
            margin-bottom: 20px;
        }
        .result-logo {
            width: 60px;
            height: 60px;
            object-fit: contain;
            border: 1px solid #cbd5e1;
            border-radius: 50%;
            padding: 4px;
            background: #ffffff;
        }
        .result-title-group h2 {
            font-size: 15px;
            font-weight: 800;
            margin-bottom: 2px;
            color: #0f172a;
            letter-spacing: 0.02em;
            font-family: 'Outfit', sans-serif;
            border: none;
            padding: 0;
            text-align: left;
        }
        .result-subtitle {
            font-size: 10px;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 500;
        }
        .result-badge-container {
            display: flex;
            justify-content: flex-end;
            margin-top: -10px;
            margin-bottom: 15px;
        }
        .overall-status-badge {
            padding: 4px 12px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.1em;
            text-transform: uppercase;
        }
        .overall-status-badge.pass {
            background: rgba(16, 185, 129, 0.12);
            color: #065f46;
            border: 1px solid rgba(16, 185, 129, 0.25);
        }
        .overall-status-badge.fail {
            background: rgba(239, 68, 68, 0.12);
            color: #991b1b;
            border: 1px solid rgba(239, 68, 68, 0.25);
        }
        .student-info-grid {
            display: grid;
            grid-template-columns: 1.2fr 1fr;
            gap: 20px;
            margin-bottom: 25px;
            background: #f8fafc;
            padding: 15px;
            border-radius: 10px;
            border: 1px solid #cbd5e1;
        }
        .info-item {
            display: flex;
            flex-direction: column;
            gap: 4px;
        }
        .info-label {
            font-size: 9px;
            font-weight: 700;
            color: #64748b;
            letter-spacing: 0.05em;
        }
        .info-value {
            font-size: 14px;
            font-weight: 600;
            color: #0f172a;
        }
        
        /* Table overrides */
        .vtu-table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
            background: #ffffff;
            border-radius: 8px;
            overflow: hidden;
            border: 1px solid #cbd5e1;
        }
        .vtu-table th {
            background-color: #1e3a8a;
            color: #ffffff;
            font-weight: 700;
            padding: 12px 14px;
            text-align: center;
            font-size: 12px;
            border: 1px solid #cbd5e1;
        }
        .vtu-table td {
            padding: 12px 14px;
            color: #334155;
            font-size: 13px;
            border: 1px solid #e2e8f0;
            text-align: center;
            font-weight: 500;
        }
        .vtu-table tr:hover {
            background: #f8fafc;
        }
        
        /* Badges inside tables */
        .badge {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 3px 10px;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }
        .badge.pass {
            background: rgba(16, 185, 129, 0.15);
            color: #065f46;
            border: 1px solid rgba(16, 185, 129, 0.3);
        }
        .badge.fail {
            background: rgba(239, 68, 68, 0.15);
            color: #991b1b;
            border: 1px solid rgba(239, 68, 68, 0.3);
        }
        
        .summary-grid {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 15px;
            margin-top: 25px;
            border-top: 1px solid #cbd5e1;
            padding-top: 20px;
        }
        .summary-item {
            background: #f8fafc;
            padding: 12px;
            border-radius: 8px;
            border: 1px solid #e2e8f0;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 6px;
        }
        .summary-label {
            font-size: 10px;
            font-weight: 700;
            color: #64748b;
            letter-spacing: 0.05em;
        }
        .summary-value {
            font-size: 18px;
            font-weight: 800;
            color: #0f172a;
        }
        .summary-value small {
            font-size: 11px;
            color: #64748b;
        }

        /* History Dashboard styles */
        .search-card {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }
        .search-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 15px;
        }
        .search-box {
            display: flex;
            gap: 10px;
            width: 100%;
            max-width: 450px;
        }
        .search-box input {
            background: #ffffff;
            border: 1px solid #cbd5e1;
            border-radius: 8px;
            padding: 11px 15px;
            color: #0f172a;
            font-family: 'Inter', sans-serif;
            outline: none;
            transition: all 0.3s ease;
        }
        .search-box input:focus {
            border-color: #3b82f6;
        }
        .search-box .btn {
            width: auto;
            padding: 10px 24px;
        }
        .table-responsive {
            overflow-x: auto;
            width: 100%;
            border-radius: 12px;
            border: 1px solid #cbd5e1;
        }
        .history-table {
            width: 100%;
            border-collapse: collapse;
        }
        .history-table th, .history-table td {
            padding: 14px 18px;
            text-align: left;
            border-bottom: 1px solid #e2e8f0;
        }
        .history-table th {
            background: #f1f5f9;
            color: #475569;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            border-bottom: 1px solid #cbd5e1;
        }
        .history-table td {
            color: #334155;
            font-size: 13.5px;
        }
        .history-table tr:hover td {
            background: #f8fafc;
            color: #0f172a;
        }
        .history-table .btn-view {
            padding: 6px 14px;
            border-radius: 6px;
            font-size: 12px;
            background: rgba(59, 130, 246, 0.1);
            color: #1d40af;
            border: 1px solid rgba(59, 130, 246, 0.3);
            cursor: pointer;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        .history-table .btn-view:hover {
            background: #2563eb;
            color: white;
            transform: translateY(-1px);
        }

        /* Modal styles */
        .modal {
            display: none;
            position: fixed;
            z-index: 100;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(15, 23, 42, 0.6);
            backdrop-filter: blur(8px);
            overflow: auto;
        }
        .modal-content {
            margin: 5% auto;
            width: 90%;
            max-width: 700px;
            position: relative;
            animation: zoomIn 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
        }
        @keyframes zoomIn {
            from {transform: scale(0.92); opacity: 0;}
            to {transform: scale(1); opacity: 1;}
        }
        .close-btn {
            position: absolute;
            right: 0;
            top: -40px;
            color: #475569;
            font-size: 32px;
            font-weight: bold;
            cursor: pointer;
            transition: all 0.2s ease;
        }
        .close-btn:hover {
            color: #ef4444;
        }
    </style>
</head>
<body>

    <div class="app-container">
        <!-- Navigation Header -->
        <header class="app-header">
            <div class="logo-area">
                <span class="logo-icon">🎓</span>
                <span class="logo-title">VTU Digital Result Portal</span>
            </div>
            <nav class="nav-tabs">
                <button class="nav-tab active" onclick="switchTab('generate-tab', this)">Generate Marksheet</button>
                <button class="nav-tab" onclick="switchTab('dashboard-tab', this); loadHistory();">Search & History</button>
            </nav>
        </header>

        <!-- Main Content -->
        <main class="main-content">
            <!-- Tab 1: Generate Form -->
            <div id="generate-tab" class="tab-pane active">
                <div class="grid-layout">
                    <!-- Form input Card -->
                    <div class="card form-card">
                        <h2>Student & Marks Entry</h2>
                        <div class="form-group">
                            <label for="name">Student Name</label>
                            <input id="name" type="text" placeholder="Enter Name">
                        </div>
                        <div class="form-group">
                            <label for="roll">USN (Roll Number)</label>
                            <input id="roll" type="text" placeholder="1VT21CS000">
                        </div>
                        <div class="separator">Subject Marks (0 - 100)</div>
                        <div class="marks-grid">
                            <div class="form-group">
                                <label for="math">Maths</label>
                                <input type="number" id="math" min="0" max="100" placeholder="e.g. 85">
                            </div>
                            <div class="form-group">
                                <label for="ddco">DDCO</label>
                                <input type="number" id="ddco" min="0" max="100" placeholder="e.g. 78">
                            </div>
                            <div class="form-group">
                                <label for="os">Operating Systems</label>
                                <input type="number" id="os" min="0" max="100" placeholder="e.g. 90">
                            </div>
                            <div class="form-group">
                                <label for="ds">Data Structures</label>
                                <input type="number" id="ds" min="0" max="100" placeholder="e.g. 45">
                            </div>
                            <div class="form-group">
                                <label for="python">Python</label>
                                <input type="number" id="python" min="0" max="100" placeholder="e.g. 95">
                            </div>
                        </div>
                        <button class="btn btn-primary" onclick="generateResult()">
                            <span>Generate Digital Marksheet</span>
                        </button>
                    </div>

                    <!-- Output Marksheet Preview Card -->
                    <div class="marksheet-wrapper">
                        <div id="result-container" class="card result-card">
                            <div class="card-empty-state" id="empty-state">
                                <div class="empty-icon">📄</div>
                                <p>Enter the student details and subject marks, then click "Generate Digital Marksheet" to preview and save the result.</p>
                            </div>
                            <div id="marksheet-content" style="display:none;"></div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Tab 2: Dashboard/History -->
            <div id="dashboard-tab" class="tab-pane">
                <div class="card search-card">
                    <div class="search-header">
                        <h2>Historical Records</h2>
                        <div class="search-box">
                            <input id="search-input" type="text" placeholder="Search by USN (Roll Number)..." oninput="debounceSearch()">
                            <button class="btn btn-primary" onclick="loadHistory()">
                                <span>Search</span>
                            </button>
                        </div>
                    </div>
                    <div class="table-responsive">
                        <table class="history-table">
                            <thead>
                                <tr>
                                    <th>USN</th>
                                    <th>Student Name</th>
                                    <th>Total Marks</th>
                                    <th>Percentage</th>
                                    <th>Grade</th>
                                    <th>Overall Status</th>
                                    <th style="text-align: center;">Action</th>
                                </tr>
                            </thead>
                            <tbody id="history-tbody">
                                <!-- Dynamic rows -->
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </main>
    </div>

    <!-- Modal for viewing historical marksheet -->
    <div id="marksheet-modal" class="modal">
        <div class="modal-content">
            <span class="close-btn" onclick="closeModal()">&times;</span>
            <div id="modal-marksheet-container" class="card result-card">
                <!-- Loaded dynamically -->
            </div>
        </div>
    </div>

    <script>
        function switchTab(tabId, element) {
            document.querySelectorAll('.tab-pane').forEach(tab => tab.classList.remove('active'));
            document.querySelectorAll('.nav-tab').forEach(btn => btn.classList.remove('active'));
            
            document.getElementById(tabId).classList.add('active');
            element.classList.add('active');
        }

        function generateResult() {
            const name = document.getElementById("name").value.trim();
            const roll = document.getElementById("roll").value.trim();
            
            if (!name || !roll) {
                alert("Please enter Name and USN");
                return;
            }
            
            const data = {
                name: name,
                roll: roll,
                marks: {
                    "Maths": parseInt(document.getElementById("math").value) || 0,
                    "DDCO": parseInt(document.getElementById("ddco").value) || 0,
                    "Operating Systems": parseInt(document.getElementById("os").value) || 0,
                    "Data Structures": parseInt(document.getElementById("ds").value) || 0,
                    "Python": parseInt(document.getElementById("python").value) || 0
                }
            };

            fetch("/generate", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data)
            })
            .then(res => res.json())
            .then(data => {
                document.getElementById("empty-state").style.display = "none";
                document.getElementById("marksheet-content").style.display = "block";
                document.getElementById("result-container").classList.add("loaded");
                document.getElementById("marksheet-content").innerHTML = renderMarksheetContent(data);
            })
            .catch(err => {
                console.error("Error generating result:", err);
                alert("Failed to generate marksheet. Check console logs.");
            });
        }

        function renderMarksheetContent(data) {
            const overallClass = data.overall_status === "PASS" ? "pass" : "fail";
            return `
                <div class="result-header">
                    <img src="/vtu_logo.png" alt="VTU Logo" class="result-logo">
                    <div class="result-title-group">
                        <h2>VISVESVARAYA TECHNOLOGICAL UNIVERSITY</h2>
                        <p class="result-subtitle">Belagavi, Karnataka, India</p>
                    </div>
                </div>
                
                <div class="result-badge-container">
                    <span class="overall-status-badge ${overallClass}">${data.overall_status}</span>
                </div>
                
                <div class="student-info-grid">
                    <div class="info-item">
                        <span class="info-label">STUDENT NAME</span>
                        <span class="info-value">${data.name}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">USN (ROLL NUMBER)</span>
                        <span class="info-value">${data.roll}</span>
                    </div>
                </div>
                
                <div class="table-container">
                    ${data.table}
                </div>
                
                <div class="summary-grid">
                    <div class="summary-item">
                        <span class="summary-label">TOTAL MARKS</span>
                        <span class="summary-value">${data.total} <small>/ 500</small></span>
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">PERCENTAGE</span>
                        <span class="summary-value">${data.percentage}%</span>
                    </div>
                    <div class="summary-item">
                        <span class="summary-label">GRADE</span>
                        <span class="summary-value">${data.grade}</span>
                    </div>
                </div>
            `;
        }

        let searchTimeout;
        function debounceSearch() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(loadHistory, 300);
        }

        function loadHistory() {
            const query = document.getElementById("search-input").value.trim();
            const url = query ? `/results?roll=${encodeURIComponent(query)}` : '/results';
            
            fetch(url)
            .then(res => res.json())
            .then(results => {
                const tbody = document.getElementById("history-tbody");
                tbody.innerHTML = "";
                
                if (results.length === 0) {
                    tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:#64748b; padding: 40px 0;">No records found.</td></tr>`;
                    return;
                }
                
                results.forEach(r => {
                    const tr = document.createElement("tr");
                    const badgeClass = r.overall_status === "PASS" ? "pass" : "fail";
                    tr.innerHTML = `
                        <td style="font-weight:700; color:#1e40af;">${r.roll}</td>
                        <td>${r.name}</td>
                        <td>${r.total} / 500</td>
                        <td>${r.percentage}%</td>
                        <td><span style="font-weight:700; font-size:15px; color:#0f172a;">${r.grade}</span></td>
                        <td><span class="badge ${badgeClass}">${r.overall_status}</span></td>
                        <td style="text-align: center;"><button class="btn-view" onclick="viewMarksheet(${r.id})">View Marksheet</button></td>
                    `;
                    tbody.appendChild(tr);
                });
            })
            .catch(err => {
                console.error("Error loading history:", err);
            });
        }

        function viewMarksheet(id) {
            fetch(`/results/${id}`)
            .then(res => res.json())
            .then(data => {
                const container = document.getElementById("modal-marksheet-container");
                container.classList.add("loaded");
                container.innerHTML = renderMarksheetContent(data);
                document.getElementById("marksheet-modal").style.display = "block";
            })
            .catch(err => {
                console.error("Error loading marksheet details:", err);
                alert("Failed to retrieve marksheet details.");
            });
        }

        function closeModal() {
            document.getElementById("marksheet-modal").style.display = "none";
        }

        // Close modal when clicking outside
        window.onclick = function(event) {
            const modal = document.getElementById("marksheet-modal");
            if (event.target == modal) {
                modal.style.display = "none";
            }
        }
    </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML_PAGE)

@app.route("/generate", methods=["POST"])
def generate_result():
    data = request.json
    name = data["name"]
    roll = data["roll"].upper().strip()
    marks = data["marks"]

    math = int(marks.get("Maths") or 0)
    ddco = int(marks.get("DDCO") or 0)
    os_mark = int(marks.get("Operating Systems") or 0)
    ds = int(marks.get("Data Structures") or 0)
    python = int(marks.get("Python") or 0)

    marks_values = [math, ddco, os_mark, ds, python]
    subjects = ["Maths", "DDCO", "Operating Systems", "Data Structures", "Python"]
    
    total = int(sum(marks_values))
    percentage = round((total / 500) * 100, 2)

    if percentage >= 90: grade = "A+"
    elif percentage >= 75: grade = "A"
    elif percentage >= 60: grade = "B"
    elif percentage >= 50: grade = "C"
    else: grade = "D"

    codes = ["BMATS301", "BCS302", "BCS303", "BCS304", "BCS306B"]

    # Subject-wise pass/fail logic: marks >= 35
    status_values = []
    overall_pass = True
    for m in marks_values:
        if m >= 35:
            status_values.append('<span class="badge pass">Pass</span>')
        else:
            status_values.append('<span class="badge fail">Fail</span>')
            overall_pass = False

    overall_status = "PASS" if overall_pass else "FAIL"

    df = pd.DataFrame({
        "Subject Code": codes,
        "Subject Name": subjects,
        "Marks": marks_values,
        "Status": status_values
    })

    table_html = df.to_html(index=False, classes='vtu-table', escape=False)

    # Save to SQLite database
    new_result = StudentResult(
        name=name,
        roll=roll,
        math=math,
        ddco=ddco,
        os=os_mark,
        ds=ds,
        python=python,
        total=total,
        percentage=percentage,
        grade=grade,
        overall_status=overall_status
    )
    db.session.add(new_result)
    db.session.commit()

    return jsonify({
        "id": new_result.id,
        "name": name,
        "roll": roll,
        "total": total,
        "percentage": percentage,
        "grade": grade,
        "overall_status": overall_status,
        "table": table_html
    })

@app.route("/results", methods=["GET"])
def get_results():
    roll = request.args.get("roll")
    if roll:
        results = StudentResult.query.filter(StudentResult.roll.like(f"%{roll.upper().strip()}%")).order_by(StudentResult.id.desc()).all()
    else:
        results = StudentResult.query.order_by(StudentResult.id.desc()).all()
    
    output = []
    for r in results:
        output.append({
            "id": r.id,
            "name": r.name,
            "roll": r.roll,
            "total": r.total,
            "percentage": r.percentage,
            "grade": r.grade,
            "overall_status": r.overall_status
        })
    return jsonify(output)

@app.route("/results/<int:result_id>", methods=["GET"])
def get_single_result(result_id):
    r = StudentResult.query.get_or_404(result_id)
    
    codes = ["BMATS301", "BCS302", "BCS303", "BCS304", "BCS306B"]
    subjects = ["Maths", "DDCO", "Operating Systems", "Data Structures", "Python"]
    marks_values = [r.math, r.ddco, r.os, r.ds, r.python]
    
    status_values = []
    for m in marks_values:
        if m >= 35:
            status_values.append('<span class="badge pass">Pass</span>')
        else:
            status_values.append('<span class="badge fail">Fail</span>')

    df = pd.DataFrame({
        "Subject Code": codes,
        "Subject Name": subjects,
        "Marks": marks_values,
        "Status": status_values
    })

    table_html = df.to_html(index=False, classes='vtu-table', escape=False)

    return jsonify({
        "id": r.id,
        "name": r.name,
        "roll": r.roll,
        "total": r.total,
        "percentage": r.percentage,
        "grade": r.grade,
        "overall_status": r.overall_status,
        "table": table_html
    })

if __name__ == "__main__":
    app.run(debug=True)
