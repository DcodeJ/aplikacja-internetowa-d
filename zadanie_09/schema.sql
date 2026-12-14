CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS offers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    product TEXT NOT NULL,
    category TEXT NOT NULL CHECK (
        category IN ('nabial', 'warzywa', 'pieczywo', 'napoje', 'inne')
    ),
    side TEXT NOT NULL CHECK (
        side IN ('oddam', 'potrzebuje')
    ),
    matched_with INTEGER UNIQUE REFERENCES offers(id)
);