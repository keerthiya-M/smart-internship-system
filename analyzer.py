"""
analyzer.py
-----------
Core logic for the Smart Internship Application Screening System.

Responsibilities:
  1. Separate valid applications from incomplete ones.
  2. Detect duplicate applications (same email).
  3. Score each valid application against company requirements.
  4. Shortlist the top-N candidates.
"""

from models import Application


# ------------------------------------------------------------------
# Company Requirements (easy to change for different roles)
# ------------------------------------------------------------------

COMPANY_REQUIREMENTS = {
    "required_role": "Data Analyst",
    "required_skills": ["Python", "SQL", "Excel"],
}

# --- Original scoring weights ---
SCORE_PER_SKILL_MATCH = 5   # per matching skill
SCORE_ROLE_MATCH = 3        # role matches required role
SCORE_IMMEDIATE_AVAIL = 2   # availability is "Immediate"

# --- Extended scoring weights ---
# GPA bands (on a 10-point scale)
SCORE_GPA_EXCELLENT = 4     # GPA >= 8.5
SCORE_GPA_GOOD = 2          # GPA >= 7.0 and < 8.5
SCORE_GPA_AVERAGE = 0       # GPA < 7.0 (no bonus)

# College tier
SCORE_COLLEGE_TIER_1 = 5    # Tier 1 (IIT / NIT / top institutes)
SCORE_COLLEGE_TIER_2 = 3    # Tier 2 (good state colleges)
SCORE_COLLEGE_TIER_3 = 1    # Tier 3 (other colleges)

# Experience (internships / part-time / projects count)
SCORE_EXP_SENIOR = 4        # >= 2 years
SCORE_EXP_MID = 2           # >= 1 year and < 2 years
SCORE_EXP_JUNIOR = 0        # < 1 year (no bonus)


# ------------------------------------------------------------------
# Step 1 – Validation
# ------------------------------------------------------------------

def separate_valid_and_incomplete(applications: list[Application]):
    """
    Iterate over all applications and split them into:
      - valid_apps   : passed all validation checks
      - incomplete   : failed one or more checks

    Returns (valid_apps, incomplete)
    """
    valid_apps = []
    incomplete = []

    for app in applications:
        if app.validate():
            valid_apps.append(app)
        else:
            incomplete.append(app)

    return valid_apps, incomplete


# ------------------------------------------------------------------
# Step 2 – Duplicate Detection
# ------------------------------------------------------------------

def detect_duplicates(applications: list[Application]):
    """
    Detect duplicate applications based on email address (case-insensitive).

    Strategy:
      - First occurrence of an email → kept as unique.
      - Subsequent occurrences → flagged as duplicates.

    Returns (unique_apps, duplicates)
    """
    seen_emails = {}   # email -> Application (first occurrence)
    unique_apps = []
    duplicates = []

    for app in applications:
        email = app.email.lower()
        if email in seen_emails:
            duplicates.append(app)
        else:
            seen_emails[email] = app
            unique_apps.append(app)

    return unique_apps, duplicates


# ------------------------------------------------------------------
# Step 3 – Scoring
# ------------------------------------------------------------------

def score_application(app: Application, requirements: dict = None) -> int:
    """
    Calculate a numeric score for a single application.

    Scoring rules:
      Original:
        +5  for each skill that matches a required skill (case-insensitive)
        +3  if preferred_role matches required_role (case-insensitive)
        +2  if availability is "Immediate"

      Extended (optional fields — skipped if field is None):
        GPA (0–10 scale):
          +4  if GPA >= 8.5  (Excellent)
          +2  if GPA >= 7.0  (Good)
           0  if GPA < 7.0   (Average)

        College Tier:
          +5  Tier 1 (IIT / NIT / top institutes)
          +3  Tier 2 (good state colleges)
          +1  Tier 3 (other colleges)

        Experience (years):
          +4  if >= 2 years
          +2  if >= 1 year
           0  if < 1 year

    Maximum possible score:
      Original  : 5*3 + 3 + 2 = 20
      Extended  : 4 + 5 + 4   = 13
      Grand max : 33

    The score is stored in app.score and also returned.
    """
    if requirements is None:
        requirements = COMPANY_REQUIREMENTS

    score = 0

    # --- Original scoring ---

    # Normalise to lowercase for comparison
    required_skills_lower = [s.lower() for s in requirements["required_skills"]]
    applicant_skills_lower = [s.lower() for s in app.skills]

    # Skill match
    for skill in applicant_skills_lower:
        if skill in required_skills_lower:
            score += SCORE_PER_SKILL_MATCH

    # Role match
    if app.preferred_role.lower() == requirements["required_role"].lower():
        score += SCORE_ROLE_MATCH

    # Availability
    if app.availability == "Immediate":
        score += SCORE_IMMEDIATE_AVAIL

    # --- Extended scoring (only if field was provided) ---

    # GPA
    if app.gpa is not None:
        if app.gpa >= 8.5:
            score += SCORE_GPA_EXCELLENT
        elif app.gpa >= 7.0:
            score += SCORE_GPA_GOOD

    # College tier
    if app.college_tier is not None:
        if app.college_tier == 1:
            score += SCORE_COLLEGE_TIER_1
        elif app.college_tier == 2:
            score += SCORE_COLLEGE_TIER_2
        elif app.college_tier == 3:
            score += SCORE_COLLEGE_TIER_3

    # Experience
    if app.experience_years is not None:
        if app.experience_years >= 2:
            score += SCORE_EXP_SENIOR
        elif app.experience_years >= 1:
            score += SCORE_EXP_MID

    app.score = score
    return score


def score_all(applications: list[Application], requirements: dict = None) -> list[Application]:
    """Score every application in the list and return the same list."""
    for app in applications:
        score_application(app, requirements)
    return applications


# ------------------------------------------------------------------
# Step 4 – Shortlisting
# ------------------------------------------------------------------

def shortlist(applications: list[Application], top_n: int = 3,
              min_score: int = 5) -> list[Application]:
    """
    Return the top-N candidates sorted by score (descending).

    Parameters
    ----------
    applications : list of Application objects (already scored)
    top_n        : maximum number of candidates to shortlist
    min_score    : candidates below this score are excluded entirely

    Returns a sorted list of shortlisted Application objects.
    """
    eligible = [app for app in applications if app.score >= min_score]
    eligible.sort(key=lambda a: a.score, reverse=True)
    return eligible[:top_n]


# ------------------------------------------------------------------
# Full Pipeline
# ------------------------------------------------------------------

def run_analysis(applications: list[Application],
                 requirements: dict = None,
                 top_n: int = 3,
                 min_score: int = 5):
    """
    Run the complete screening pipeline and return a results dictionary.

    Pipeline:
      raw applications
        → validate  → incomplete / valid
        → deduplicate valid → unique / duplicates
        → score unique
        → shortlist

    Returns
    -------
    dict with keys:
      total, incomplete, duplicates, unique, shortlisted, requirements
    """
    if requirements is None:
        requirements = COMPANY_REQUIREMENTS

    # Step 1 – Validate
    valid_apps, incomplete = separate_valid_and_incomplete(applications)

    # Step 2 – Deduplicate (only among valid apps)
    unique_apps, duplicates = detect_duplicates(valid_apps)

    # Step 3 – Score
    score_all(unique_apps, requirements)

    # Step 4 – Shortlist
    shortlisted = shortlist(unique_apps, top_n=top_n, min_score=min_score)

    return {
        "total": len(applications),
        "incomplete": incomplete,
        "duplicates": duplicates,
        "unique": unique_apps,
        "shortlisted": shortlisted,
        "requirements": requirements,
    }
