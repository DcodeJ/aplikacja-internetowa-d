from config import CATEGORIES, SIDES
from services.errors import Conflict, InvalidInput, NotFound
from services.helpers import required, transaction

def listing(db, uid, category = None):
    rows = db.execute(
        "SELECT o.*, partner.product AS matched_item "
        "FROM offers as o "
        "LEFT JOIN offers AS partner ON partner.id = o.matched_with "
        "WHERE (? IS NULL OR o.category = ?) "
        "ORDER BY o.id",
        (category, category),
    ).fetchall()

    result = []
    for row in rows:
        record = dict(row)
        record["mine"] = record.pop("user_id") == uid
        result.append(record)

    return result

def create(db, uid, data):
    with db:
        offer_id = db.execute(
            "INSERT INTO offers(user_id, product, category, side) "
            "VALUES (?, ?, ?, ?)",
            (uid, data.product, data.category, data.side),
        ).lastrowid

    return next(
        record for record in listing(db, uid)
        if record["id"] == offer_id
    )

def match(db, uid, offer_id, data):
    with transaction(db):
        own = required(
            db,
            "SELECT * FROM offers WHERE id = ? AND user_id = ?",
            (offer_id, uid),
        )

        if offer_id == data.with_id:
            raise InvalidInput(
                "Nie można połączyć oferty z nią samą.",
                "with_id",
            )

        partner = required(
            db,
            "SELECT * FROM offers WHERE ID = ?",
            (data.with_id,),
            "with_id",
        )

        if own["user_id"] == partner["user_id"]:
            raise Conflict("Oferty muszą należeć do różnych osób.", "with_id")
        if own["category"] != partner["category"]:
            raise Conflict("Kategorie muszą być jednakowe.", "with_id")
        if own["side"] == partner["side"]:
            raise Conflict("Strony muszą być przeciwne.", "with_id")
        if own["matched_with"] is not None or partner["matched_with"] is not None:
            raise Conflict("Jedna z ofert ma już parę.", "with_id")

        db.execute(
            "UPDATE offers SET matched_with = ? WHERE id = ?",
            (partner["id"], own["id"]),
        )

        db.execute(
            "UPDATE offers SET matched_with = ? WHERE id = ?",
            (own["id"], partner["id"]),
        )

    return next(
        record for record in listing(db, uid)
        if record["id"] == offer_id
    )

def unmatch(db, uid, offer_id):
    with transaction(db):
        first = required(
            db,
            "SELECT * FROM offers WHERE id = ?",
            (offer_id,),
        )

        if first["matched_with"] is None:
            raise NotFound("Oferta nie ma pary.")

        second = required(
            db,
            "SELECT * FROM offers WHERE id = ?",
            (first["matched_with"],),
        )

        if uid not in (first["user_id"], second["user_id"]):
            raise NotFound("Nie znaleziono pary.")

        db.execute(
            "UPDATE offers SET matched_with = NULL WHERE id IN (?, ?)",
            (first["id"], second["id"]),
        )

def summary(db, uid):
    records = listing(db, uid)
    free = [
        record for record in records
        if record["matched_with"] is None
    ]

    return {
        "pairs": (len(records) - len(free)) // 2,
        "unmatched": {
            side: sum(record["side"] == side for record in free)
            for side in SIDES
        },
        "categories": {
            category: sum(record["category"] == category for record in free)
            for category in CATEGORIES
        },
    }