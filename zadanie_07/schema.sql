CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS steps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    name TEXT NOT NULL,
    stage TEXT NOT NULL CHECK (
        stage in ('formalnosci', 'sprzet', 'szkolenia', 'dostepy', 'praca')
    ),
    depends_on INTEGER REFERENCES steps(id),
    done_date TEXT
);