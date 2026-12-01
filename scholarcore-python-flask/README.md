# Student Record and Academic Management System

**Course:** Computational Thinking and Basic Programming (B.Tech AI & Data Science)

## 1. Problem Statement
Educational institutions require a reliable, error-free system to store student records, compute subject percentages, assign grades uniformly, and track attendance eligibility. Manual spreadsheet tracking introduces calculation mistakes and makes searching slow.

## 2. Computational Thinking Decomposition
- **Decomposition:** Split the system into 5 independent modules: Student Registry, Academic Marks, Attendance Tracking, Result Evaluation, and Search/Reporting.
- **Pattern Recognition:** Both marks evaluation and attendance tracking follow an *Input -> Validate -> Aggregate -> Threshold Classify* pattern.
- **Abstraction:** Core tables represent `students`, `subjects`, `marks`, and `attendance` with normalized foreign-key relationships.
- **Algorithm Design:** Deterministic O(1) grading functions and O(n) aggregation over student subject lists.

## 3. How to Run Locally (Python / Flask)
```bash
pip install -r requirements.txt
python app.py
```
Then open `http://127.0.0.1:5000` in your browser.

To run unit tests:
```bash
python -m unittest test_app.py
```
