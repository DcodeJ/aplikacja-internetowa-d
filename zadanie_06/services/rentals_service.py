import sqlite3
from config import RATE_TIERS
from services.errors import Conflict, NotFound
from services.helpers import required, transaction, zlote

def breakdown(days):
    parts = []
    previous_limit = 0
    remaining = days

    for limit, rate_gr in RATE_TIERS:
        count = (
            remaining
            if limit is None
            else min(remaining, limit - previous_limit)
        )
        fee_gr = count * rate_gr

        parts.append({
            "tier": (
                f"{previous_limit + 1}+"
                if limit is None
                else f"{previous_limit + 1}-{limit}"
            ),
            "days": count,
            "rate_gr": rate_gr,
            "rate": zlote(rate_gr),
            "fee_gr": fee_gr,
            "fee": zlote(fee_gr),
        })

        remaining -= count
        if limit is not None:
            previous_limit = limit
    return parts

def enrich(row):
    record = dict(row)
    parts = breakdown(record["days"])
    record["fee"] = zlote(record["fee_gr"])
    record["breakdown"] = parts
    record["breakdown_text"] = " + ".join(
        f'{part["days"]} * {zlote(part["rate_gr"])} zł'
        for part in parts
        if part["days"] > 0
    )
    return record

def listing(db, uid, q=""):
    rows = db.execute(
        "SELECT * FROM rentals "
        "WHERE user_id = ? AND item LIKE ? "
        "ORDER by date, id",
        (uid, f"%{q}%"),
    ).fetchall()
    return [enrich(row) for row in rows]

def create(db, uid, data):
    fee_gr = sum(part["fee_gr"] for part in breakdown(data.days))

    try:
        with transaction(db):
            rental_id = db.execute(
                "INSERT INTO rentals "
                "(user_id, item, date, days, fee_gr) "
                "VALUES (?, ?, ?, ?, ?)",
                (uid, data.item, data.date.isoformat(), data.days, fee_gr)
            ).lastrowid
    except sqlite3.IntegrityError as error:
        raise Conflict(
            "Sprzęt jest już wynajęty na ten dzień.",
            "item",
        ) from error

    return enrich(
        required(
            db,
            "SELECT * FROM rentals WHERE id = ? AND user_id = ?",
            (rental_id, uid)
        )
    )

def remove(db, uid, rental_id):
    with transaction(db):
        result = db.execute(
            "DELETE FROM rentals WHERE id = ? AND user_id = ?",
            (rental_id, uid),
        )
        if result.rowcount == 0:
            raise NotFound("Nie znaleziono wynajmu.")

def summary(db, uid):
    totals = breakdown(0)

    for rental in listing(db, uid):
        for total, part in zip(totals, rental["breakdown"]):
            total["days"] += part["days"]
            total["fee_gr"] += part["fee_gr"]

    for total in totals:
        total["fee"] = zlote(total["fee_gr"])

    return totals