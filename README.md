#Tutoring Manager

A REST API and lightweight web application for managing tutoring students, logging sessions, recording assessment marks, and tracking student progress and earnings. Built with Python, FastAPI, SQLite, Pydantic, vanilla JavaScript, and pytest.

## Features

- **Student Management:** Create, list, fetch, update, and delete student profiles with grade, subject, hourly rate, and notes.
- **Session Tracking:** Log tutoring sessions per student (date, duration in hours, topic, notes) and delete sessions.
- **Assessment Marks:** Record and delete test marks with strict validation (valid ISO dates and `score <= max_score`).
- **Progress & Earnings Analytics:** Calculates total sessions, hours taught, earnings, average percentage scores, and score trends (`improving`, `declining`, `stable`, or `insufficient data`) per student and across the whole dashboard.
- **Minimal Frontend:** Plain HTML and vanilla JavaScript interface served directly by FastAPI to test dashboard totals, student management, progress summaries, and session logging in the browser.
- **Automated Testing:** 11 pytest tests covering CRUD endpoints, validation errors (`422`), missing resources (`404`), cascade deletes, and analytics edge cases.

##Tech Stack

- **Backend:** Python 3, FastAPI, Uvicorn
- **Database:** SQLite (`sqlite3`)
- **Validation:** Pydantic
- **Frontend:** HTML, Vanilla JavaScript (`fetch` API)
- **Testing:** pytest, httpx (`TestClient`)

## Project Structure
├── main.py              # FastAPI app, API routes, lifespan DB init, static file serving
├── database.py          # SQLite connection helper, table creation, parameterized SQL queries
├── schemas.py           # Pydantic request/response models and custom validation rules
├── analytics.py         # Pure Python progress, earnings, and score-trend calculations
├── static/
│   ├── index.html       # Minimal frontend markup
│   └── app.js           # Client-side fetch calls and DOM updates
├── tests/
│   ├── conftest.py                      # Isolated temporary SQLite DB fixture (tmp_path + monkeypatch)
│   ├── test_students.py                 # Student CRUD and error-handling tests
│   └── test_sessions_marks_analytics.py # Sessions, marks, cascade delete, and analytics tests
├── tables.sql           # Reference SQL schema
├── api_contract.md      # Endpoint and status code specification
├── requirements.txt     # Pinned Python dependencies
└── screenshots/         # App and Swagger UI screenshots

## API Endpoints
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the HTML frontend |
| `GET` | `/students` | List all students |
| `POST` | `/students` | Create a new student (`201`) |
| `GET` | `/students/{student_id}` | Fetch a single student |
| `PUT` | `/students/{student_id}` | Update a student |
| `DELETE` | `/students/{student_id}` | Delete a student and cascade-delete their sessions/marks (`204`) |
| `POST` | `/students/{student_id}/sessions` | Log a tutoring session (`201`) |
| `GET` | `/students/{student_id}/sessions` | List sessions for a student |
| `DELETE` | `/sessions/{session_id}` | Delete a session (`204`) |
| `POST` | `/students/{student_id}/marks` | Record an assessment mark (`201`) |
| `GET` | `/students/{student_id}/marks` | List marks for a student |
| `DELETE` | `/marks/{mark_id}` | Delete a mark (`204`) |
| `GET` | `/students/{student_id}/progress` | Student hours, earnings, average mark, and trend |
| `GET` | `/dashboard` | Overall totals and average across all students |

## Running Locally

1. **Clone the repository:**
   ```Terminal
   git clone [https://github.com/alienlegend23/](https://github.com/alienlegend23/)TutoringAppManager.git
   cd TutoringAppManager
   ```

2. **Create and activate a virtual environment:**
   ```Terminal
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```Terminal
   pip install -r requirements.txt
   ```

4. **Start the server:**
   ```Terminal
   uvicorn main:app --reload
   ```

5. **Open in your browser:**
   - Web app: `http://127.0.0.1:8000/`
   - Interactive API docs: `http://127.0.0.1:8000/docs`

## Running Tests

```bash
python -m pytest -v
```

Tests run against a fresh temporary SQLite database created per test via pytest's `tmp_path` fixture and `monkeypatch`, leaving the local development database untouched.

## Architecture & Design Decisions

- **Separation of Concerns:** Database queries (`database.py`), input/output validation (`schemas.py`), analytics math (`analytics.py`), and HTTP routing (`main.py`) are isolated into dedicated modules so business logic can be tested independently of FastAPI.
- **SQLite Referential Integrity:** Because SQLite leaves foreign key enforcement disabled by default, every connection runs `PRAGMA foreign_keys = ON;`. Child tables (`sessions`, `marks`) use `ON DELETE CASCADE` so deleting a student leaves no orphaned records.
- **Parameterized Queries:** All SQL statements use `?` placeholders instead of string interpolation to prevent SQL injection and safely handle special characters like apostrophes in notes.
- **Trend Edge-Case Handling:** Marks are ordered chronologically before computing trends. Students with 0 marks return `null` for their average (avoiding division by zero), and students with fewer than 2 marks return `insufficient data`.
- **Same-Origin Frontend:** Mounting `static/` inside FastAPI lets the browser load the HTML/JS frontend and call the JSON API from the same host and port, avoiding CORS configuration overhead.