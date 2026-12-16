from decimal import Decimal, ROUND_HALF_UP
from config import COLLECTION_CATEGORIES
from services.errors import NotFound
from services.helpers import money, required, transaction

def listing(db, uid, category=None):
    rows = db.execute(
        "SELECT * FROM purchases "
        "WHERE user_id = ? "
        "AND (? IS NULL OR category = ?) "
        "ORDER BY date, id",
        (uid, category, category),
    ).fetchall()

    return [dict(row) for row in rows]

def create(db, uid, data):
    per_collector = money(data.amount / data.collectors_count)

    with db:
        purchase_id = db.execute(
            "INSERT INTO purchases "
            "(user_id, date, description, category, amount,"
            "collectors_count, per_collector) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                uid,
                data.date.isoformat(),
                data.description,
                data.category,
                money(data.amount),
                data.collectors_count,
                per_collector,
            ),
        ).lastrowid

        return required(
            db,
            "SELECT * FROM purchases WHERE id = ? AND user_id = ?",
            (purchase_id, uid),
        )

def remove(db, uid, purchase_id):
    with transaction(db):
        result = db.execute(
            "DELETE FROM purchases WHERE id = ? AND user_id = ?",
            (purchase_id, uid),
        )
        if result.rowcount == 0:
            raise NotFound("Nie znaleziono wydatku.")

def summary(db, uid):
    rows = listing(db, uid)

    total = sum(
        (Decimal(row["amount"]) for row in rows),
        Decimal("0"),
    )

    categories = []
    if total:
        for category in COLLECTION_CATEGORIES:
            part = sum(
                (
                    Decimal(row["amount"])
                    for row in rows
                    if row["category"] == category
                ),
                Decimal("0"),
            )

            if part:
                percent = (
                    part / total * Decimal("100")
                ).quantize(
                    Decimal("1"),
                    rounding=ROUND_HALF_UP,
                )

                categories.append({
                    "category": category,
                    "amount": money(part),
                    "percent": str(percent),
                })

    return {
        "total": money(total),
        "categories": categories,
    }