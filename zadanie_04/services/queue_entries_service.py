from config import MAX_ACTIVE, PRIORITIES
from services.errors import Conflict, NotFound
from services.helpers import transaction

def queue(db):
    rows = db.execute(
        "SELECT * FROM queue_entries "
        "ORDER BY CASE priority "
        "WHEN 'chlodniczy' THEN 0 "
        "WHEN 'zwykly' THEN 1 "
        "ELSE 2 END, submitted_date, id" 
    ).fetchall()

    return [
        dict(row, position=position)
        for position, row in enumerate(rows, start=1)
    ]

def listing(db, uid, priority=None):
    return [
        row for row in queue(db)
        if row["user_id"] == uid
        and (priority is None or row["priority"] == priority)
    ]

def create(db, uid, data):
    with transaction(db):
        count = db.execute(
            "SELECT COUNT(*) FROM queue_entries WHERE user_id = ?",
            (uid,),
        ).fetchone()[0]

        if count >= MAX_ACTIVE:
            raise Conflict(
                f"W kolejce masz już {count} aktywne zgłoszenia. "
                f"Limit wynosi {MAX_ACTIVE}."
            )

        entry_id = db.execute(
            "INSERT into queue_entries "
            "(user_id, shipment, priority, pallets) "
            "VALUES (?, ?, ?, ?)",
            (uid, data.shipment, data.priority, data.pallets),
        ).lastrowid

    return next(
        row for row in listing(db, uid) if row["id"] == entry_id
    )

def remove(db, uid, entry_id):
    with transaction(db):
        result = db.execute(
            "DELETE FROM queue_entries WHERE id = ? AND user_id = ?",
            (entry_id, uid),
        )
        if result.rowcount == 0:
            raise NotFound("Nie znaleziono zgłoszenia.")

def summary(db, uid):
    rows = queue(db)
    my_positions = [
        row["position"] for row in rows if row["user_id"] == uid
    ]

    return {
        "priorities": {
            priority: sum(row["priority"] == priority for row in rows)
            for priority in PRIORITIES
        },
        "total": len(rows),
        "best_position": min(my_positions, default=None),
    }