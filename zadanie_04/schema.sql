CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS queue_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    shipment TEXT NOT NULL,
    priority TEXT NOT NULL CHECK (
        priority in ('chlodniczy', 'zwykly', 'gabaryt')
    ),
    pallets INTEGER NOT NULL CHECK (pallets BETWEEN 1 AND 33),
    submitted_date TEXT NOT NULL DEFAULT (date('now', 'localtime'))
);