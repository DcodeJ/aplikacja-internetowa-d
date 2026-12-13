from datetime import date
from config import WARN_DAYS
from services.errors import Conflict
from services.helpers import required, transaction

def enrich(row):
    record = dict(row)
    days_left = (
        date.fromisoformat(record["valid_until"]) - date.today()
    ).days

    if days_left < 0:
        status = "wygasly"
    elif days_left <= WARN_DAYS:
        status = "wygasa"
    else:
        status = "wazny"

    record["days_left"] = days_left
    record["status"] = status
    return record

def listing(db, uid, status=None):
    rows = db.execute(
        "SELECT * FROM inspections "
        "WHERE user_id = ? ORDER BY valid_until, id",
        (uid,),
    ).fetchall()

    records = [enrich(row) for row in rows]
    return [
        record for record in records
        if status is None or record["status"] == status
    ]

def create(db, uid, data):
    with db:
        inspection_id = db.execute(
            "INSERT INTO inspections "
            "(user_id, location, kind, issued_date, valid_until) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                uid,
                data.location,
                data.kind,
                data.issued_date.isoformat(),
                data.valid_until.isoformat(),
            ),
        ).lastrowid

    return enrich(required(
        db,
        "SELECT * FROM inspections WHERE id = ? AND user_id = ?",
        (inspection_id, uid),
    ))

def renew(db, uid, inspection_id, data):
    with transaction(db):
        record = required(
            db,
            "SELECT * FROM inspections WHERE id = ? AND user_id = ?",
            (inspection_id, uid),
        )

        if data.valid_until <= date.fromisoformat(record["valid_until"]):
            raise Conflict(
                "Nowa data musi być późniejsza niż obecna.",
                "valid_until",
            )

        db.execute(
            "UPDATE inspections SET valid_until = ? "
            "WHERE id = ? AND user_id = ?",
            (data.valid_until.isoformat(), inspection_id, uid),
        )

    return enrich(required(
        db,
        "SELECT * FROM inspections WHERE id = ? AND user_id = ?",
        (inspection_id, uid),
    ))

def summary(db, uid):
    records = listing(db, uid)
    counts = {"wazny": 0, "wygasa": 0, "wygasly": 0}

    for record in records:
        counts[record["status"]] += 1

    upcoming = [
        record["valid_until"]
        for record in records
        if record["days_left"] >= 0
    ]
    return {
        "counts": counts,
        "nearest": min(upcoming, default=None),
    }