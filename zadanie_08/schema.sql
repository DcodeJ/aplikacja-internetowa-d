CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS inspections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    location TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (
        kind IN ('gazowy', 'kominiarski', 'elektryczny')
    ),
    issued_date TEXT NOT NULL,
    valid_until TEXT NOT NULL
);