from datetime import date
from services.errors import Conflict
from services.helpers import required, transaction

def enrich(row):
    record = dict(row)

    if record["due_date"] is None:
        record["days_overdue"] = None
    else:
        days = (
            date.today() - date.fromisoformat(record["due_date"])
        ).days
        record["days_overdue"] = max(0, days)

    return record

def listing(db, uid, q=""):
    rows = db.execute(
        "SELECT * FROM apparatus "
        "WHERE user_id = ? AND name LIKE ? "
        "ORDER by id",
        (uid, f"%{q}%"),
    ).fetchall()

    return [enrich(row) for row in rows]

def create(db, uid, data):
    with db:
        device_id = db.execute(
            "INSERT INTO apparatus(user_id, name, reg_no, calib_year) "
            "VALUES (?, ?, ?, ?)",
            (uid, data.name, data.reg_no, data.calib_year),
        ).lastrowid

    return enrich(required(
        db,
        "SELECT * FROM apparatus WHERE id = ? AND user_id = ?",
        (device_id, uid),
    ))

def checkout(db, uid, device_id, data):
    with transaction(db):
        record = required(
            db,
            "SELECT * FROM apparatus WHERE id = ? AND user_id = ?",
            (device_id, uid),
        )

        if record["due_date"] is not None:
            raise Conflict("Urządzenie jest już pobrane.")

        db.execute(
            "UPDATE apparatus SET due_date = ? "
            "WHERE id = ? AND user_id = ?",
            (data.due_date.isoformat(), device_id, uid),
        )

    return enrich(required(
        db,
        "SELECT * FROM apparatus WHERE id = ? AND user_id = ?",
        (device_id, uid),
    ))

def checkin(db, uid, device_id):
    with transaction(db):
        record = required(
            db,
            "SELECT * FROM apparatus WHERE id = ? AND user_id = ?",
            (device_id, uid),
        )

        if record["due_date"] is None:
            raise Conflict("Urządzenie nie jest pobrane.")

        db.execute(
            "UPDATE apparatus SET due_date = NULL "
            "WHERE id = ? AND user_id = ?",
            (device_id, uid),
        )

def summary(db, uid):
    overdue = [
        record for record in listing(db, uid)
        if record["days_overdue"] is not None
        and record["days_overdue"] > 0
    ]
    overdue.sort(
        key=lambda record: (-record["days_overdue"], record["id"])
    )

    return {
        "count" : len(overdue),
        "total_days_overdue": sum(
            record["days_overdue"] for record in overdue
        ),
        "items": overdue,
    }