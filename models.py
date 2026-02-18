"""
models.py
---------
Defines the Application data model for the Smart Internship Screening System.
Handles field validation and email format checking.
"""

import re


class Application:
    """Represents a single internship application."""

    REQUIRED_FIELDS = ["name", "email", "college", "skills", "preferred_role", "availability"]
    VALID_AVAILABILITY = {"Immediate", "1 Month", "3 Months"}
    VALID_COLLEGE_TIERS = {1, 2, 3}   # 1 = top-tier (IIT/NIT), 2 = mid, 3 = others

    def __init__(self, name="", email="", college="", skills=None,
                 preferred_role="", availability="",
                 gpa=None, college_tier=None, experience_years=None):
        self.name = name.strip() if name else ""
        self.email = email.strip().lower() if email else ""
        self.college = college.strip() if college else ""
        self.skills = [s.strip() for s in skills if s.strip()] if skills else []
        self.preferred_role = preferred_role.strip() if preferred_role else ""
        self.availability = availability.strip() if availability else ""

        # --- Extended fields (optional, default None = not provided) ---
        self.gpa = float(gpa) if gpa is not None else None          # 0.0 – 10.0 scale
        self.college_tier = int(college_tier) if college_tier is not None else None  # 1 / 2 / 3
        self.experience_years = float(experience_years) if experience_years is not None else None  # years

        self.score = 0
        self.issues = []  # List of validation issues found

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------

    def validate(self):
        """
        Check for missing / invalid fields.
        Returns True if the application is complete and valid.
        Populates self.issues with human-readable problem descriptions.
        """
        self.issues = []

        # 1. Check for empty required string fields
        if not self.name:
            self.issues.append("Missing: name")
        if not self.email:
            self.issues.append("Missing: email")
        if not self.college:
            self.issues.append("Missing: college")
        if not self.preferred_role:
            self.issues.append("Missing: preferred_role")
        if not self.availability:
            self.issues.append("Missing: availability")

        # 2. Email format check (basic RFC-style pattern)
        if self.email and not re.match(r"^[\w.\-+]+@[\w\-]+\.[a-zA-Z]{2,}$", self.email):
            self.issues.append(f"Invalid email format: '{self.email}'")

        # 3. Skills list must not be empty
        if not self.skills:
            self.issues.append("Missing: skills (empty list)")

        # 4. Availability must be one of the accepted values
        if self.availability and self.availability not in self.VALID_AVAILABILITY:
            self.issues.append(
                f"Invalid availability '{self.availability}'. "
                f"Accepted: {', '.join(sorted(self.VALID_AVAILABILITY))}"
            )

        # 5. GPA range check (optional field — only validate if provided)
        if self.gpa is not None and not (0.0 <= self.gpa <= 10.0):
            self.issues.append(f"Invalid GPA '{self.gpa}'. Must be between 0.0 and 10.0")

        # 6. College tier check (optional field)
        if self.college_tier is not None and self.college_tier not in self.VALID_COLLEGE_TIERS:
            self.issues.append(
                f"Invalid college_tier '{self.college_tier}'. Accepted: 1, 2, 3"
            )

        # 7. Experience years check (optional field)
        if self.experience_years is not None and self.experience_years < 0:
            self.issues.append(
                f"Invalid experience_years '{self.experience_years}'. Must be >= 0"
            )

        return len(self.issues) == 0

    @property
    def is_valid(self):
        return self.validate()

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------

    def __repr__(self):
        return (
            f"Application(name='{self.name}', email='{self.email}', "
            f"college='{self.college}', skills={self.skills}, "
            f"preferred_role='{self.preferred_role}', availability='{self.availability}', "
            f"gpa={self.gpa}, college_tier={self.college_tier}, "
            f"experience_years={self.experience_years})"
        )

    def summary(self):
        """Return a short one-line summary string."""
        return (
            f"[{self.name}] | {self.email} | {self.college} | "
            f"Role: {self.preferred_role} | Avail: {self.availability} | "
            f"Skills: {', '.join(self.skills) if self.skills else 'None'} | "
            f"GPA: {self.gpa if self.gpa is not None else 'N/A'} | "
            f"Tier: {self.college_tier if self.college_tier is not None else 'N/A'} | "
            f"Exp: {self.experience_years if self.experience_years is not None else 'N/A'} yrs | "
            f"Score: {self.score}"
        )
