"""
main.py
-------
Entry point for the Smart Internship Application Screening System.

Usage:
    python main.py                        # uses sample_data.json
    python main.py --file my_data.json    # uses a custom JSON file
    python main.py --top 5                # shortlist top 5 (default: 3)
"""

import json
import argparse
import os
from models import Application
from analyzer import run_analysis, COMPANY_REQUIREMENTS


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------

SEPARATOR = "=" * 65


def load_applications_from_json(filepath: str) -> list[Application]:
    """Read a JSON file and return a list of Application objects."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    apps = []
    for entry in data:
        app = Application(
            name=entry.get("name", ""),
            email=entry.get("email", ""),
            college=entry.get("college", ""),
            skills=entry.get("skills", []),
            preferred_role=entry.get("preferred_role", ""),
            availability=entry.get("availability", ""),
            # Extended optional fields
            gpa=entry.get("gpa"),
            college_tier=entry.get("college_tier"),
            experience_years=entry.get("experience_years"),
        )
        apps.append(app)
    return apps


def print_section(title: str):
    print(f"\n{SEPARATOR}")
    print(f"  {title}")
    print(SEPARATOR)


def _fmt(value, suffix=""):
    """Format an optional value; show 'N/A' if None."""
    return f"{value}{suffix}" if value is not None else "N/A"


def print_results(results: dict):
    """Pretty-print the full analysis results to the console."""

    req = results["requirements"]

    print_section("COMPANY REQUIREMENTS")
    print(f"  Role   : {req['required_role']}")
    print(f"  Skills : {', '.join(req['required_skills'])}")

    print_section(f"SUMMARY  (Total received: {results['total']})")
    print(f"  ✅  Valid & Unique   : {len(results['unique'])}")
    print(f"  ❌  Incomplete       : {len(results['incomplete'])}")
    print(f"  🔁  Duplicates       : {len(results['duplicates'])}")
    print(f"  🏆  Shortlisted      : {len(results['shortlisted'])}")

    # ---- Incomplete ----
    print_section(f"INCOMPLETE APPLICATIONS  ({len(results['incomplete'])})")
    if results["incomplete"]:
        for i, app in enumerate(results["incomplete"], 1):
            print(f"\n  [{i}] Name  : {app.name or '(blank)'}")
            print(f"      Email : {app.email or '(blank)'}")
            for issue in app.issues:
                print(f"      ⚠  {issue}")
    else:
        print("  None found.")

    # ---- Duplicates ----
    print_section(f"DUPLICATE APPLICATIONS  ({len(results['duplicates'])})")
    if results["duplicates"]:
        for i, app in enumerate(results["duplicates"], 1):
            print(f"\n  [{i}] Name  : {app.name}")
            print(f"      Email : {app.email}  ← duplicate email")
    else:
        print("  None found.")

    # ---- All valid & unique (scored) ----
    print_section("ALL VALID CANDIDATES  (scored)")
    if results["unique"]:
        sorted_unique = sorted(results["unique"], key=lambda a: a.score, reverse=True)
        for i, app in enumerate(sorted_unique, 1):
            print(f"\n  [{i}] {app.name}")
            print(f"      Email          : {app.email}")
            print(f"      College        : {app.college}")
            print(f"      Skills         : {', '.join(app.skills)}")
            print(f"      Role           : {app.preferred_role}")
            print(f"      Availability   : {app.availability}")
            print(f"      GPA            : {_fmt(app.gpa, '/10')}")
            print(f"      College Tier   : {_fmt(app.college_tier)}")
            print(f"      Experience     : {_fmt(app.experience_years, ' yrs')}")
            print(f"      Score          : {app.score}")
    else:
        print("  No valid candidates.")

    # ---- Shortlisted ----
    print_section(f"🏆  SHORTLISTED CANDIDATES  (Top {len(results['shortlisted'])})")
    if results["shortlisted"]:
        for rank, app in enumerate(results["shortlisted"], 1):
            print(f"\n  Rank #{rank}  —  {app.name}")
            print(f"    Email          : {app.email}")
            print(f"    College        : {app.college}")
            print(f"    Skills         : {', '.join(app.skills)}")
            print(f"    Role           : {app.preferred_role}")
            print(f"    Availability   : {app.availability}")
            print(f"    GPA            : {_fmt(app.gpa, '/10')}")
            print(f"    College Tier   : {_fmt(app.college_tier)}")
            print(f"    Experience     : {_fmt(app.experience_years, ' yrs')}")
            print(f"    Score          : {app.score}")
    else:
        print("  No candidates met the minimum score threshold.")

    print(f"\n{SEPARATOR}\n")


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Smart Internship Application Screening System"
    )
    parser.add_argument(
        "--file", "-f",
        default=os.path.join(os.path.dirname(__file__), "sample_data.json"),
        help="Path to JSON file containing applications (default: sample_data.json)"
    )
    parser.add_argument(
        "--top", "-t",
        type=int,
        default=3,
        help="Number of candidates to shortlist (default: 3)"
    )
    parser.add_argument(
        "--min-score", "-m",
        type=int,
        default=5,
        help="Minimum score required for shortlisting (default: 5)"
    )
    args = parser.parse_args()

    print(f"\n{'='*65}")
    print("   SMART INTERNSHIP APPLICATION SCREENING SYSTEM")
    print(f"{'='*65}")
    print(f"  Loading applications from: {args.file}")

    applications = load_applications_from_json(args.file)
    print(f"  {len(applications)} application(s) loaded.")

    results = run_analysis(
        applications,
        requirements=COMPANY_REQUIREMENTS,
        top_n=args.top,
        min_score=args.min_score,
    )

    print_results(results)


if __name__ == "__main__":
    main()
