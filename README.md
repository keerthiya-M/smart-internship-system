# Smart Internship Application Screening System

A clean, explainable Python project that automates the screening of internship applications using validation, duplicate detection, and a scoring-based shortlisting algorithm.

---

## Project Structure

```
smart_internship_system/
│
├── main.py           # Entry point — run this to screen applications
├── models.py         # Application data model + validation logic
├── analyzer.py       # Core logic: validation, deduplication, scoring, shortlisting
├── test_cases.py     # 25+ unit tests using Python's built-in unittest
├── sample_data.json  # 7 sample applications (valid, incomplete, duplicate)
└── README.md         # This file
```

---

## How to Run

> **Requirements:** Python 3.10 or higher. No external libraries needed.

### 1. Screen applications (default sample data)

```bash
cd smart_internship_system
python main.py
```

### 2. Use a custom JSON file

```bash
python main.py --file path/to/your_data.json
```

### 3. Change the number of shortlisted candidates

```bash
python main.py --top 5
```

### 4. Change the minimum score threshold

```bash
python main.py --min-score 10
```

### 5. Run all unit tests

```bash
python test_cases.py
```

---

## Features

| Feature | Description |
|---|---|
| **Validation** | Detects missing fields, invalid email format, empty skill list, invalid availability value |
| **Duplicate Detection** | Flags applications sharing the same email (case-insensitive) |
| **Scoring** | +5 per matching skill, +3 for role match, +2 for Immediate availability |
| **Shortlisting** | Sorts by score, filters by minimum threshold, returns top-N candidates |
| **CLI** | Accepts `--file`, `--top`, `--min-score` arguments |
| **Unit Tests** | 25+ tests across all modules using `unittest` |

---

## Scoring System

Company requirements (configurable in `analyzer.py`):

- **Required Role:** Data Analyst  
- **Required Skills:** Python, SQL, Excel

| Condition | Points |
|---|---|
| Each matching skill | +5 |
| Role matches required role | +3 |
| Availability is "Immediate" | +2 |
| **Maximum possible score** | **20** |

---

## Sample Input (`sample_data.json`)

7 applications are included:

| # | Name | Type |
|---|---|---|
| 1 | Keerthiya Raj | ✅ Perfect match (score: 20) |
| 2 | Arjun Sharma | ✅ Valid, partial match |
| 3 | Priya Nair | ✅ Valid, good match |
| 4 | Duplicate Keerthiya | 🔁 Duplicate (same email as #1) |
| 5 | Incomplete Applicant | ❌ Missing email + skills |
| 6 | Ravi Kumar | ✅ Valid, low score |
| 7 | Sneha Patel | ✅ Valid, high match |

---

## Sample Output

```
=================================================================
   SMART INTERNSHIP APPLICATION SCREENING SYSTEM
=================================================================
  Loading applications from: sample_data.json
  7 application(s) loaded.

=================================================================
  COMPANY REQUIREMENTS
=================================================================
  Role   : Data Analyst
  Skills : Python, SQL, Excel

=================================================================
  SUMMARY  (Total received: 7)
=================================================================
  ✅  Valid & Unique   : 5
  ❌  Incomplete       : 1
  🔁  Duplicates       : 1
  🏆  Shortlisted      : 3

=================================================================
  🏆  SHORTLISTED CANDIDATES  (Top 3)
=================================================================

  Rank #1  —  Keerthiya Raj
    Score : 20

  Rank #2  —  Sneha Patel
    Score : 17

  Rank #3  —  Priya Nair
    Score : 15
```

---

## Test Results

Run `python test_cases.py` to see:

```
Ran 25 tests in 0.002s
OK
```

Test categories:
- `TestApplicationValidation` — 8 tests
- `TestSeparateValidAndIncomplete` — 3 tests
- `TestDuplicateDetection` — 4 tests
- `TestScoring` — 6 tests
- `TestShortlisting` — 4 tests
- `TestFullPipeline` — 6 tests (end-to-end)

---

## Interview Q&A

**Q: Why scoring instead of rule-based filtering?**  
A: Scoring is flexible — it ranks candidates relatively rather than binary pass/fail. A candidate with 2 skills is better than one with 1 skill, even if neither has all 3.

**Q: How does this scale to 10,000 applications?**  
A: The current algorithm is O(n). For 10,000 applications, it runs in milliseconds. For larger scale, we'd use a database (PostgreSQL), batch processing, and async I/O.

**Q: How to improve duplicate detection?**  
A: Beyond email, we could use fuzzy name matching (e.g., `fuzzywuzzy` library), phone number matching, or a composite key (name + college + phone).

**Q: How to integrate with a database?**  
A: Replace the JSON loader with SQLAlchemy ORM models. Each `Application` maps to a database row. The `analyzer.py` logic stays unchanged.

**Q: What if skill names differ ("Python" vs "python")?**  
A: Already handled — all skill comparisons are case-insensitive (`.lower()`).

---

## Author

Built for the Smart Internship Screening System project.  
Language: Python 3.10+  
No external dependencies required.
