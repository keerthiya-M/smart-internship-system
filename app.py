"""
app.py
------
Flask web server for the Smart Internship Application Screening System.

Routes:
  GET  /          → serves the single-page frontend
  POST /analyze   → accepts JSON applications, returns analysis results
  GET  /sample    → returns sample_data.json contents

Usage:
  pip install flask
  python app.py
  Open http://127.0.0.1:5000
"""

import json
import os
from flask import Flask, render_template, request, jsonify
from models import Application
from analyzer import run_analysis, COMPANY_REQUIREMENTS

app = Flask(__name__)

SAMPLE_DATA_PATH = os.path.join(os.path.dirname(__file__), "sample_data.json")


# ------------------------------------------------------------------
# Routes
# ------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/sample")
def sample():
    """Return the sample_data.json contents so the frontend can load them."""
    with open(SAMPLE_DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return jsonify(data)


@app.route("/analyze", methods=["POST"])
def analyze():
    """
    Accepts a JSON body:
      {
        "applications": [ { ...fields... }, ... ],
        "top_n": 3,
        "min_score": 5
      }

    Returns:
      {
        "total": int,
        "incomplete": [ { name, email, issues } ],
        "duplicates": [ { name, email } ],
        "unique": [ { ...scored fields... } ],
        "shortlisted": [ { ...scored fields... } ],
        "requirements": { required_role, required_skills }
      }
    """
    body = request.get_json(force=True)
    raw = body.get("applications", [])
    top_n = int(body.get("top_n", 3))
    min_score = int(body.get("min_score", 5))

    # Build Application objects
    applications = []
    for entry in raw:
        app_obj = Application(
            name=entry.get("name", ""),
            email=entry.get("email", ""),
            college=entry.get("college", ""),
            skills=entry.get("skills", []),
            preferred_role=entry.get("preferred_role", ""),
            availability=entry.get("availability", ""),
            gpa=entry.get("gpa"),
            college_tier=entry.get("college_tier"),
            experience_years=entry.get("experience_years"),
        )
        applications.append(app_obj)

    results = run_analysis(applications, requirements=COMPANY_REQUIREMENTS,
                           top_n=top_n, min_score=min_score)

    def serialize(a):
        return {
            "name": a.name,
            "email": a.email,
            "college": a.college,
            "skills": a.skills,
            "preferred_role": a.preferred_role,
            "availability": a.availability,
            "gpa": a.gpa,
            "college_tier": a.college_tier,
            "experience_years": a.experience_years,
            "score": a.score,
            "issues": a.issues,
        }

    return jsonify({
        "total": results["total"],
        "incomplete": [serialize(a) for a in results["incomplete"]],
        "duplicates": [serialize(a) for a in results["duplicates"]],
        "unique": [serialize(a) for a in results["unique"]],
        "shortlisted": [serialize(a) for a in results["shortlisted"]],
        "requirements": results["requirements"],
    })


# ------------------------------------------------------------------
# Entry point
# ------------------------------------------------------------------

if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  Smart Internship Screening System — Web App")
    print("  Open: http://127.0.0.1:5000")
    print("=" * 55 + "\n")
    app.run(debug=True, port=5000)
