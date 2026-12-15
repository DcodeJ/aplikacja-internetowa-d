from datetime import datetime, timedelta
from config import PITCHES
from services.errors import Conflict, InvalidInput, NotFound
from services.helpers import required, transaction

def listing(db, uid, pitch=None, day=None):
    day_text = day.isoformat() if day else None

    rows = db.execute(
        "SELECT * FROM pitch_slots "
        "WHERE user_id = ? "
        "AND (? IS NULL OR pitch = ?) "
        "AND (? IS NULL OR date = ?) "
        "ORDER BY date, start_time, id",
        (uid, pitch, pitch, day_text, day_text),
    ).fetchall()

    return [dict(row) for row in rows]

def create(db, uid, data):
    start = datetime.strptime(data.start_time, "%H:%M")
    start_min = start.hour * 60 + start.minute
    end_min = start_min + data.duration_min

    if start_min < 8 * 60 or end_min > 21 * 60:
        raise InvalidInput(
            "Boiska są czynne od 08:00 do 21:00.",
            "start_time",
        )

    end_time = (
        start + timedelta(minutes=data.duration_min)
    ).strftime("%H:%M")

    with transaction(db):
        collision = db.execute(
            "SELECT start_time, end_time FROM pitch_slots "
            "WHERE pitch = ? AND date = ? "
            "AND start_time < ? AND end_time > ? "
            "LIMIT 1",
            (
                data.pitch,
                data.date.isoformat(),
                end_time,
                data.start_time,
            ),
        ).fetchone()

        if collision:
            raise Conflict(
                f"Termin zajęty: "
                f"{collision['start_time']}-{collision['end_time']}.",
                "start_time",
            )

        slot_id = db.execute(
            "INSERT INTO pitch_slots "
            "(user_id, pitch, date, start_time, "
            "duration_min, end_time, team) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                uid,
                data.pitch,
                data.date.isoformat(),
                data.start_time,
                data.duration_min,
                end_time,
                data.team,
            ),
        ).lastrowid

    return required(
        db,
        "SELECT * FROM pitch_slots WHERE id = ? AND user_id = ?",
        (slot_id, uid),
    )

def remove(db, uid, slot_id):
    with transaction(db):
        result = db.execute(
            "DELETE FROM pitch_slots WHERE id = ? AND user_id = ?",
            (slot_id, uid),
        )
        if result.rowcount == 0:
            raise NotFound("Nie znaleziono rezerwacji.")

def summary(db, uid):
    usage = {pitch: 0 for pitch in PITCHES}

    rows = db.execute(
        "SELECT pitch, SUM(duration_min) AS minutes "
        "FROM pitch_slots "
        "WHERE user_id = ? GROUP BY pitch",
        (uid,),
    )

    for row in rows:
        usage[row["pitch"]] = row["minutes"]

    return usage