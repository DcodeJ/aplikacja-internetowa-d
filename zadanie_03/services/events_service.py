import sqlite3

from services.errors import Conflict, NotFound
from services.helpers import required, transaction

def listing(db, user_id, q=""):
    rows = db.execute(
        """
        SELECT
            e.id,
            e.name,
            e.venue,
            e.date,
            e.capacity,
            COUNT(s.id) AS taken,
            EXISTS (
                SELECT 1
                FROM entries AS own
                WHERE own.event_id = e.id AND own.user_id = ?
            ) AS mine
        FROM events AS e
        LEFT JOIN entries AS s ON s.event_id = e.id
        WHERE e.name LIKE ?
        GROUP BY e.id
        ORDER BY e.date, e.id
        """,
        (user_id, f"%{q}%"),
    ).fetchall()

    result = []
    for row in rows:
        event = dict(row)
        event["free"] = event["capacity"] - event["taken"]
        event["mine"] = bool(event["mine"])
        result.append(event)

    return result

def create(db, user_id, data):
    try:
        with db:
            cursor = db.execute(
                """
                INSERT INTO EVENTS (user_id, name, venue, date, capacity)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    data.name,
                    data.venue,
                    data.date.isoformat(),
                    data.capacity,
                ),
            )
    except sqlite3.IntegrityError as exc:
        raise Conflict(
            "Zawody o tej nazwie i dacie już istnieją.",
            "name",
        ) from exc

    return next(
        event for event in listing(db, user_id)
        if event["id"] == cursor.lastrowid
    )

def signup(db, user_id, event_id):
    try:
        with transaction(db):
            event = required(
                db,
                "SELECT id, capacity FROM events WHERE id = ?",
                (event_id,),
            )

            already_signed_up = db.execute(
                """
                SELECT 1 FROM entries
                WHERE event_id = ? AND user_id = ?
                """,
                (event_id, user_id),
            ).fetchone()

            if already_signed_up:
                raise Conflict("Jesteś już zapisany na te zawody.")

            taken = db.execute(
                "SELECT COUNT(*) FROM entries WHERE event_id = ?",
                (event_id,),
            ).fetchone()[0]

            if taken >= event["capacity"]:
                raise Conflict("Brak wolnych miejsc.")

            db.execute(
                "INSERT INTO entries (event_id, user_id) VALUES (?, ?)",
                (event_id, user_id),
            )
    except sqlite3.IntegrityError as exc:
        raise Conflict("Jesteś już zapisany na te zawody.") from exc
        
    return next(    
        event for event in listing(db, user_id)
        if event["id"] == event_id
    )

def withdraw(db, user_id, event_id):
    with transaction(db):
        cursor = db.execute(
            """
            DELETE FROM entries
            WHERE event_id = ? AND user_id = ?
            """,
            (event_id, user_id),
        )
        if cursor.rowcount == 0:
            raise NotFound("Nie masz zapisu na te zawody.")

def summary(db, user_id):
    events = listing(db, user_id)

    return {
        "full_count": sum(event["free"] == 0 for event in events),
        "items": [
            {
                "name": event["name"],
                "percent": round (
                    event["taken"] / event["capacity"] * 100
                ),
            }
            for event in events
        ],
    }