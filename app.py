import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Database configuration: Stores assessment history for governance auditability
DB_PATH = 'governance_assessments.db'

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS assessments 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  project_name TEXT, 
                  stage TEXT, 
                  score INTEGER, 
                  risk_level TEXT)''')
    conn.commit()
    conn.close()

# ---------------------------------------------------------
# GOVERNANCE LOGIC FUNCTIONS
# ---------------------------------------------------------

def calculate_score(responses):
    """
    Calculates the compliance score based on ZTA controls.
    Each 'Yes' response adds 12.5 points (Total 8 controls = 100%).
    This scoring logic quantifies technical verification for governance.
    """
    yes_count = sum(1 for value in responses.values() if value == 'yes')
    return int((yes_count / 8) * 100)

def classify_risk(score):
    """
    Classifies the governance risk based on the compliance score.
    Relates to the level of 'Implicit Trust' remaining in the project.
    Low Score = High Implicit Trust = High Governance Risk.
    """
    if score >= 80:
        return "Low Risk"
    elif score >= 50:
        return "Medium Risk"
    else:
        return "High Risk"

def generate_recommendations(responses):
    """
    Generates specific governance recommendations based on missing ZTA controls.
    Maps technical gaps to governance improvements for project assurance.
    """
    recommendations = []
    
    # Mapping keys to human-readable names and advice
    mappings = {
        'mfa': ("Multi-factor Authentication", "Implement MFA to ensure strong identity-based accountability."),
        'verify': ("Continuous Verification", "Enable continuous session verification to reduce trust-over-time risks."),
        'privilege': ("Least Privilege", "Restrict access to the absolute minimum required to limit the blast radius."),
        'rbac': ("Role-Based Access Control", "Define clear roles to ensure administrative compliance and segregation of duties."),
        'logging': ("Logging", "Centralise logs to provide evidence for future governance audits."),
        'monitoring': ("Activity Monitoring", "Implement real-time monitoring to detect anomalies in remote staff behaviour."),
        'audit': ("Audit Logs", "Ensure audit trails are immutable to maintain forensic accountability."),
        'compliance': ("Compliance Documentation", "Document all ZTA control mappings to satisfy Scottish Cyber Resilience mandates.")
    }

    missing_controls = []
    for key, (name, advice) in mappings.items():
        if responses.get(key) != 'yes':
            missing_controls.append(name)
            recommendations.append(advice)
            
    return missing_controls, recommendations

# ---------------------------------------------------------
# FLASK ROUTES
# ---------------------------------------------------------

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/assess', methods=['POST'])
def assess():
    # Capture form data
    project_name = request.form.get('project_name')
    stage = request.form.get('stage')
    
    # Capture ZTA control responses
    responses = {
        'mfa': request.form.get('mfa'),
        'verify': request.form.get('verify'),
        'privilege': request.form.get('privilege'),
        'rbac': request.form.get('rbac'),
        'logging': request.form.get('logging'),
        'monitoring': request.form.get('monitoring'),
        'audit': request.form.get('audit'),
        'compliance': request.form.get('compliance')
    }

    # Calculate metrics
    score = calculate_score(responses)
    risk_level = classify_risk(score)
    missing, recommendations = generate_recommendations(responses)

    # Persistence for Governance Record Keeping
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO assessments (project_name, stage, score, risk_level) VALUES (?, ?, ?, ?)",
                  (project_name, stage, score, risk_level))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")

    return render_template('result.html', 
                           project_name=project_name,
                           stage=stage,
                           score=score, 
                           risk_level=risk_level, 
                           missing=missing, 
                           recommendations=recommendations)

if __name__ == '__main__':
    init_db()
    print("NHS Governance Assessment Tool Started...")
    app.run(debug=True, port=5000)
