from datetime import date
from services.errors import Conflict
from services.helpers import required, transaction

def listing(db, uid, stage=None):
    rows = db.execute(
        "SELECT s.*, p.done_date AS parent_done "
        "FROM steps AS s "
        "LEFT JOIN steps AS p ON p.id = s.depends_on "
        "WHERE s.user_id = ? AND (? IS NULL OR s.stage = ?) "
        "ORDER by s.id",
        (uid, stage, stage),
    ).fetchall()

    result = []
    for row in rows:
        record = dict(row)

        if record["done_date"]:
            state = "wykonane"
        elif record["depends_on"] is not None and not record["parent_done"]:
            state = "zablokowane"
        else:
            state = "gotowe"

        record.pop("parent_done")
        record["state"] = state
        record["blocked"] = state == "zablokowane"
        result.append(record)

    return result

def create(db, uid, data):
    with transaction(db):
        if data.depends_on is not None:
            required(
                db,
                "SELECT id FROM steps WHERE id = ? AND user_id = ?",
                (data.depends_on, uid),
                "depends_on",
            )

        step_id = db.execute(
            "INSERT INTO steps (user_id, name, stage, depends_on) "
            "VALUES (?, ?, ?, ?)",
            (uid, data.name, data.stage, data.depends_on),
        ).lastrowid

    return next(row for row in listing(db, uid) if row["id"] == step_id)

def done(db, uid, step_id):
    with transaction(db):
        required(
            db,
            "SELECT id FROM steps WHERE id = ? AND user_id = ?",
            (step_id, uid),
        )
        step = next(row for row in listing(db, uid) if row["id"] == step_id)

        if step["blocked"]:
            raise Conflict("Najpierw wykonaj poprzedni krok.")

        db.execute(
            "UPDATE steps SET done_date = COALESCE(done_date, ?) "
            "WHERE id = ? AND user_id = ?",
            (date.today().isoformat(), step_id, uid),
        )

    return next(row for row in listing(db, uid) if row["id"] == step_id)

def undo(db, uid, step_id):
    with transaction(db):
        required(
            db,
            "SELECT id FROM steps WHERE id = ? AND user_id = ?",
            (step_id, uid),
        )

        completed_child = db.execute(
            "SELECT 1 FROM steps "
            "WHERE depends_on = ? AND user_id = ? "
            "AND done_date IS NOT NULL",
            (step_id, uid),
        ).fetchone()

        if completed_child:
            raise Conflict("Najpierw cofnij wykonanie zależnych kroków.")

        db.execute(
            "UPDATE steps SET done_date = NULL "
            "WHERE id = ? AND user_id = ?",
            (step_id, uid),
        )

def summary(db, uid):
    counts = {"wykonane": 0, "gotowe": 0, "zablokowane": 0}

    for step in listing(db, uid):
        counts[step["state"]] += 1

    return counts