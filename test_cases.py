"""
test_cases.py
-------------
Unit tests for the Smart Internship Application Screening System.

Run with:
    python test_cases.py

All tests use Python's built-in `unittest` module — no extra libraries needed.
"""

import unittest
from models import Application
from analyzer import (
    separate_valid_and_incomplete,
    detect_duplicates,
    score_application,
    shortlist,
    run_analysis,
    COMPANY_REQUIREMENTS,
    SCORE_GPA_EXCELLENT,
    SCORE_GPA_GOOD,
    SCORE_COLLEGE_TIER_1,
    SCORE_COLLEGE_TIER_2,
    SCORE_COLLEGE_TIER_3,
    SCORE_EXP_SENIOR,
    SCORE_EXP_MID,
)


# ------------------------------------------------------------------
# Helper: build a perfect application quickly
# ------------------------------------------------------------------

def make_app(**kwargs):
    """Create an Application with sensible defaults; override with kwargs."""
    defaults = {
        "name": "Test User",
        "email": "test@example.com",
        "college": "Test College",
        "skills": ["Python", "SQL"],
        "preferred_role": "Data Analyst",
        "availability": "Immediate",
        # Extended fields default to None (not provided)
        "gpa": None,
        "college_tier": None,
        "experience_years": None,
    }
    defaults.update(kwargs)
    return Application(**defaults)


# ==================================================================
# 1. Model Validation Tests
# ==================================================================

class TestApplicationValidation(unittest.TestCase):

    def test_valid_application_passes(self):
        """A fully filled application should be valid."""
        app = make_app()
        self.assertTrue(app.validate(), f"Expected valid, got issues: {app.issues}")

    def test_missing_name_is_invalid(self):
        app = make_app(name="")
        self.assertFalse(app.validate())
        self.assertIn("Missing: name", app.issues)

    def test_missing_email_is_invalid(self):
        app = make_app(email="")
        self.assertFalse(app.validate())
        self.assertIn("Missing: email", app.issues)

    def test_invalid_email_format(self):
        app = make_app(email="not-an-email")
        self.assertFalse(app.validate())
        self.assertTrue(any("Invalid email" in issue for issue in app.issues))

    def test_empty_skills_is_invalid(self):
        app = make_app(skills=[])
        self.assertFalse(app.validate())
        self.assertIn("Missing: skills (empty list)", app.issues)

    def test_invalid_availability_value(self):
        app = make_app(availability="Next Year")
        self.assertFalse(app.validate())
        self.assertTrue(any("Invalid availability" in issue for issue in app.issues))

    def test_multiple_missing_fields(self):
        """Application missing name AND email should report both issues."""
        app = make_app(name="", email="")
        self.assertFalse(app.validate())
        self.assertIn("Missing: name", app.issues)
        self.assertIn("Missing: email", app.issues)

    def test_valid_availability_options(self):
        for avail in ["Immediate", "1 Month", "3 Months"]:
            app = make_app(availability=avail)
            self.assertTrue(app.validate(), f"'{avail}' should be valid")

    # --- Extended field validation ---

    def test_invalid_gpa_too_high(self):
        app = make_app(gpa=11.0)
        self.assertFalse(app.validate())
        self.assertTrue(any("Invalid GPA" in issue for issue in app.issues))

    def test_invalid_gpa_negative(self):
        app = make_app(gpa=-1.0)
        self.assertFalse(app.validate())
        self.assertTrue(any("Invalid GPA" in issue for issue in app.issues))

    def test_valid_gpa_boundary_values(self):
        for gpa in [0.0, 5.0, 10.0]:
            app = make_app(gpa=gpa)
            self.assertTrue(app.validate(), f"GPA {gpa} should be valid")

    def test_invalid_college_tier(self):
        app = make_app(college_tier=4)
        self.assertFalse(app.validate())
        self.assertTrue(any("Invalid college_tier" in issue for issue in app.issues))

    def test_valid_college_tiers(self):
        for tier in [1, 2, 3]:
            app = make_app(college_tier=tier)
            self.assertTrue(app.validate(), f"Tier {tier} should be valid")

    def test_invalid_experience_negative(self):
        app = make_app(experience_years=-0.5)
        self.assertFalse(app.validate())
        self.assertTrue(any("Invalid experience_years" in issue for issue in app.issues))

    def test_none_optional_fields_are_valid(self):
        """All optional fields set to None should still produce a valid application."""
        app = make_app(gpa=None, college_tier=None, experience_years=None)
        self.assertTrue(app.validate())


# ==================================================================
# 2. Validation Separation Tests
# ==================================================================

class TestSeparateValidAndIncomplete(unittest.TestCase):

    def setUp(self):
        self.apps = [
            make_app(name="Alice", email="alice@example.com"),          # valid
            make_app(name="Bob",   email="bob@example.com"),            # valid
            make_app(name="",      email="incomplete@example.com"),     # incomplete
            make_app(name="Dave",  email="bad-email", skills=[]),       # incomplete (2 issues)
        ]

    def test_correct_split_counts(self):
        valid, incomplete = separate_valid_and_incomplete(self.apps)
        self.assertEqual(len(valid), 2)
        self.assertEqual(len(incomplete), 2)

    def test_valid_apps_have_no_issues(self):
        valid, _ = separate_valid_and_incomplete(self.apps)
        for app in valid:
            self.assertEqual(len(app.issues), 0)

    def test_incomplete_apps_have_issues(self):
        _, incomplete = separate_valid_and_incomplete(self.apps)
        for app in incomplete:
            self.assertGreater(len(app.issues), 0)


# ==================================================================
# 3. Duplicate Detection Tests
# ==================================================================

class TestDuplicateDetection(unittest.TestCase):

    def test_no_duplicates(self):
        apps = [
            make_app(email="a@example.com"),
            make_app(email="b@example.com"),
        ]
        unique, dupes = detect_duplicates(apps)
        self.assertEqual(len(unique), 2)
        self.assertEqual(len(dupes), 0)

    def test_one_duplicate(self):
        apps = [
            make_app(name="Original",  email="same@example.com"),
            make_app(name="Duplicate", email="same@example.com"),
        ]
        unique, dupes = detect_duplicates(apps)
        self.assertEqual(len(unique), 1)
        self.assertEqual(len(dupes), 1)
        self.assertEqual(unique[0].name, "Original")
        self.assertEqual(dupes[0].name, "Duplicate")

    def test_case_insensitive_email_detection(self):
        """Emails differing only in case should be treated as duplicates."""
        apps = [
            make_app(email="User@Example.COM"),
            make_app(email="user@example.com"),
        ]
        unique, dupes = detect_duplicates(apps)
        self.assertEqual(len(unique), 1)
        self.assertEqual(len(dupes), 1)

    def test_multiple_duplicates_same_email(self):
        apps = [
            make_app(name="First",  email="dup@example.com"),
            make_app(name="Second", email="dup@example.com"),
            make_app(name="Third",  email="dup@example.com"),
        ]
        unique, dupes = detect_duplicates(apps)
        self.assertEqual(len(unique), 1)
        self.assertEqual(len(dupes), 2)


# ==================================================================
# 4. Original Scoring Tests
# ==================================================================

class TestScoring(unittest.TestCase):

    def test_perfect_match_score(self):
        """All 3 skills match + role match + Immediate = 5*3 + 3 + 2 = 20."""
        app = make_app(
            skills=["Python", "SQL", "Excel"],
            preferred_role="Data Analyst",
            availability="Immediate",
        )
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 20)

    def test_no_match_score(self):
        """No matching skills, wrong role, not immediate → score = 0."""
        app = make_app(
            skills=["Java", "C++"],
            preferred_role="Backend Developer",
            availability="3 Months",
        )
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 0)

    def test_partial_skill_match(self):
        """Only Python matches → 5 points."""
        app = make_app(
            skills=["Python", "Java"],
            preferred_role="Backend Developer",
            availability="3 Months",
        )
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 5)

    def test_role_match_adds_points(self):
        """Role match alone adds 3 points."""
        app = make_app(
            skills=["Java"],
            preferred_role="Data Analyst",
            availability="3 Months",
        )
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 3)

    def test_immediate_availability_adds_points(self):
        """Immediate availability alone adds 2 points."""
        app = make_app(
            skills=["Java"],
            preferred_role="Backend Developer",
            availability="Immediate",
        )
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 2)

    def test_case_insensitive_skill_matching(self):
        """'python' (lowercase) should still match 'Python' requirement."""
        app = make_app(
            skills=["python", "sql"],
            preferred_role="Data Analyst",
            availability="Immediate",
        )
        score = score_application(app, COMPANY_REQUIREMENTS)
        # 2 skills * 5 + role 3 + immediate 2 = 15
        self.assertEqual(score, 15)


# ==================================================================
# 5. Extended Scoring Tests (GPA, College Tier, Experience)
# ==================================================================

class TestExtendedScoring(unittest.TestCase):

    # --- GPA ---

    def test_gpa_excellent_adds_correct_points(self):
        """GPA >= 8.5 should add SCORE_GPA_EXCELLENT points."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       gpa=9.0)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_GPA_EXCELLENT)

    def test_gpa_good_adds_correct_points(self):
        """GPA >= 7.0 and < 8.5 should add SCORE_GPA_GOOD points."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       gpa=7.5)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_GPA_GOOD)

    def test_gpa_average_adds_no_points(self):
        """GPA < 7.0 should add 0 points."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       gpa=6.0)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 0)

    def test_gpa_none_adds_no_points(self):
        """GPA = None (not provided) should add 0 points."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       gpa=None)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 0)

    def test_gpa_boundary_8_5_is_excellent(self):
        """GPA exactly 8.5 should qualify as Excellent."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       gpa=8.5)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_GPA_EXCELLENT)

    def test_gpa_boundary_7_0_is_good(self):
        """GPA exactly 7.0 should qualify as Good."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       gpa=7.0)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_GPA_GOOD)

    # --- College Tier ---

    def test_tier_1_adds_correct_points(self):
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       college_tier=1)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_COLLEGE_TIER_1)

    def test_tier_2_adds_correct_points(self):
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       college_tier=2)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_COLLEGE_TIER_2)

    def test_tier_3_adds_correct_points(self):
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       college_tier=3)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_COLLEGE_TIER_3)

    def test_tier_none_adds_no_points(self):
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       college_tier=None)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 0)

    # --- Experience ---

    def test_experience_senior_adds_correct_points(self):
        """>= 2 years experience should add SCORE_EXP_SENIOR points."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       experience_years=2.0)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_EXP_SENIOR)

    def test_experience_mid_adds_correct_points(self):
        """1 <= experience < 2 should add SCORE_EXP_MID points."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       experience_years=1.0)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, SCORE_EXP_MID)

    def test_experience_junior_adds_no_points(self):
        """< 1 year experience should add 0 points."""
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       experience_years=0.5)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 0)

    def test_experience_none_adds_no_points(self):
        app = make_app(skills=["Java"], preferred_role="Backend", availability="3 Months",
                       experience_years=None)
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 0)

    # --- Combined extended scoring ---

    def test_max_extended_score(self):
        """
        Max extended score = GPA excellent (4) + Tier 1 (5) + Senior exp (4) = 13.
        Combined with max original (20) = 33.
        """
        app = make_app(
            skills=["Python", "SQL", "Excel"],
            preferred_role="Data Analyst",
            availability="Immediate",
            gpa=9.5,
            college_tier=1,
            experience_years=3.0,
        )
        score = score_application(app, COMPANY_REQUIREMENTS)
        self.assertEqual(score, 33)

    def test_extended_fields_stack_with_original(self):
        """Extended scoring should add on top of original scoring."""
        # Original only: 2 skills * 5 + role 3 + immediate 2 = 15
        app_original = make_app(
            skills=["Python", "SQL"],
            preferred_role="Data Analyst",
            availability="Immediate",
        )
        original_score = score_application(app_original, COMPANY_REQUIREMENTS)

        # Same + Tier 2 (3 pts)
        app_extended = make_app(
            skills=["Python", "SQL"],
            preferred_role="Data Analyst",
            availability="Immediate",
            college_tier=2,
        )
        extended_score = score_application(app_extended, COMPANY_REQUIREMENTS)
        self.assertEqual(extended_score, original_score + SCORE_COLLEGE_TIER_2)


# ==================================================================
# 6. Shortlisting Tests
# ==================================================================

class TestShortlisting(unittest.TestCase):

    def _make_scored_app(self, name, score):
        app = make_app(name=name, email=f"{name.lower().replace(' ', '')}@x.com")
        app.score = score
        return app

    def test_top_n_returned(self):
        apps = [
            self._make_scored_app("A", 20),
            self._make_scored_app("B", 15),
            self._make_scored_app("C", 10),
            self._make_scored_app("D", 5),
        ]
        result = shortlist(apps, top_n=2, min_score=0)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].name, "A")
        self.assertEqual(result[1].name, "B")

    def test_min_score_filter(self):
        apps = [
            self._make_scored_app("High", 20),
            self._make_scored_app("Low",  2),
        ]
        result = shortlist(apps, top_n=5, min_score=5)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].name, "High")

    def test_empty_list_returns_empty(self):
        result = shortlist([], top_n=3, min_score=5)
        self.assertEqual(result, [])

    def test_sorted_descending(self):
        apps = [
            self._make_scored_app("C", 10),
            self._make_scored_app("A", 20),
            self._make_scored_app("B", 15),
        ]
        result = shortlist(apps, top_n=3, min_score=0)
        scores = [a.score for a in result]
        self.assertEqual(scores, sorted(scores, reverse=True))


# ==================================================================
# 7. Full Pipeline Integration Test
# ==================================================================

class TestFullPipeline(unittest.TestCase):

    def setUp(self):
        """Build a realistic set of 7 applications for end-to-end testing."""
        self.apps = [
            # Perfect candidate — all 3 skills + role + immediate + excellent GPA + tier 1 + senior exp
            make_app(name="Keerthiya Raj",   email="keerthiya@gmail.com",
                     skills=["Python", "SQL", "Excel"],
                     preferred_role="Data Analyst", availability="Immediate",
                     gpa=9.1, college_tier=1, experience_years=2.5),
            # Good candidate (2 skills, role match, immediate, good GPA, tier 2, mid exp)
            make_app(name="Sneha Patel",     email="sneha@gmail.com",
                     skills=["Python", "SQL"],
                     preferred_role="Data Analyst", availability="Immediate",
                     gpa=8.0, college_tier=2, experience_years=1.5),
            # Partial match (1 skill, wrong role, 1 month, average GPA, tier 1)
            make_app(name="Arjun Sharma",    email="arjun@yahoo.com",
                     skills=["Python"],
                     preferred_role="ML Engineer", availability="1 Month",
                     gpa=8.7, college_tier=1, experience_years=2.0),
            # Duplicate of Keerthiya
            make_app(name="Dup Keerthiya",   email="keerthiya@gmail.com",
                     skills=["Python"],
                     preferred_role="Data Analyst", availability="3 Months"),
            # Incomplete (missing email)
            make_app(name="Incomplete User", email="",
                     skills=["SQL"],
                     preferred_role="Data Analyst", availability="Immediate"),
            # Low scorer
            make_app(name="Ravi Kumar",      email="ravi@gmail.com",
                     skills=["Excel"],
                     preferred_role="Business Analyst", availability="3 Months",
                     gpa=6.5, college_tier=3, experience_years=0.0),
            # Another good candidate
            make_app(name="Priya Nair",      email="priya@outlook.com",
                     skills=["SQL", "Excel"],
                     preferred_role="Data Analyst", availability="Immediate",
                     gpa=7.8, college_tier=1, experience_years=0.5),
        ]

    def test_total_count(self):
        results = run_analysis(self.apps)
        self.assertEqual(results["total"], 7)

    def test_incomplete_count(self):
        results = run_analysis(self.apps)
        self.assertEqual(len(results["incomplete"]), 1)

    def test_duplicate_count(self):
        results = run_analysis(self.apps)
        self.assertEqual(len(results["duplicates"]), 1)

    def test_shortlisted_count_default(self):
        results = run_analysis(self.apps, top_n=3, min_score=5)
        self.assertLessEqual(len(results["shortlisted"]), 3)

    def test_top_candidate_is_highest_scorer(self):
        results = run_analysis(self.apps, top_n=3, min_score=0)
        shortlisted = results["shortlisted"]
        self.assertGreater(len(shortlisted), 0)
        top_score = shortlisted[0].score
        for app in shortlisted[1:]:
            self.assertLessEqual(app.score, top_score)

    def test_keerthiya_is_top_candidate(self):
        """Keerthiya: 3 skills(15) + role(3) + immediate(2) + GPA 9.1 excellent(4) + tier1(5) + senior exp(4) = 33."""
        results = run_analysis(self.apps, top_n=3, min_score=0)
        top = results["shortlisted"][0]
        self.assertEqual(top.name, "Keerthiya Raj")
        self.assertEqual(top.score, 33)


# ==================================================================
# Run
# ==================================================================

if __name__ == "__main__":
    print("=" * 65)
    print("  RUNNING ALL TEST CASES")
    print("=" * 65)
    unittest.main(verbosity=2)
