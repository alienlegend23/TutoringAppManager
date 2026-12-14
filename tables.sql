PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL CHECK (length(trim(full_name)) > 0),
    grade TEXT NOT NULL CHECK (length(trim(grade)) > 0),
    subject TEXT NOT NULL CHECK (length(trim(subject)) > 0),
    hourly_rate REAL NOT NULL CHECK (hourly_rate >= 0),
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    session_date TEXT NOT NULL,
    duration_hours REAL NOT NULL CHECK (duration_hours > 0),
    topic TEXT NOT NULL CHECK (length(trim(topic)) > 0),
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    assessment_name TEXT NOT NULL CHECK (length(trim(assessment_name)) > 0),
    score REAL NOT NULL CHECK (score >= 0),
    max_score REAL NOT NULL CHECK (max_score > 0),
    assessment_date TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    CHECK (score <= max_score),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- the checking rules are to add an extra layer of protection on topn of the other server layers 