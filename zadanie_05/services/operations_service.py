from decimal import Decimal
from config import OPERATION_KINDS
from services.errors import Conflict
from services.helpers import money, required, transaction

def listing(db, uid, kind=None):
    rows = db.execute(
        "SELECT * FROM operations WHERE user_id = ? "
        "ORDER BY date, id",
        (uid,),
    ).fetchall()

    balance = Decimal("0")
    result = []

    for index, row in enumerate(rows):
        record = dict(row)
        amount = Decimal(record["amount"])

        if record["kind"] == "doladowanie":
            balance += amount
        else:
            balance -= amount

        record["amount"] = money(amount)
        record["balance_after"] = money(balance)
        record["is_last"] = index == len(rows) - 1

        if kind is None or record["kind"] == kind:
            result.append(record)

    return result

def summary(db, uid):
    totals = {kind: Decimal("0") for kind in OPERATION_KINDS}

    for record in listing(db, uid):
        totals[record["kind"]] += Decimal(record["amount"])

    return {
        "balance": money(totals["doladowanie"] - totals["tankowanie"]),
        "doladowanie": money(totals["doladowanie"]),
        "tankowanie" : money(totals["tankowanie"]),
    }

def create(db, uid, data):
    with transaction(db):
        records = listing(db, uid)
        latest = records[-1] if records else None

        if latest and data.date.isoformat() < latest["date"]:
            raise Conflict("Data jest wcześniejsza niż ostatnia operacja.", "date")

        balance = (
            Decimal(latest["balance_after"]
                    if latest else Decimal("0"))
        )

        if data.kind == "tankowanie" and data.amount > balance:
            raise Conflict(
                f"Dostępne saldo: {money(balance)} zł.",
                "amount",
            )

        operations_id = db.execute (
            "INSERT INTO operations "
            "(user_id, date, description, kind, amount) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                uid,
                data.date.isoformat(),
                data.description,
                data.kind,
                money(data.amount),
            ),
        ).lastrowid

    return next (
        record for record in listing(db, uid)
        if record["id"] == operations_id
    )

def remove(db, uid, operation_id):
    with transaction(db):
        required(
            db,
            "SELECT id FROM operations WHERE id = ? AND user_id = ?",
            (operation_id, uid),
        )

        latest = db.execute(
            "SELECt id FROM operations WHERE user_id = ? "
            "ORDER by date DESC, id DESC LIMIT 1",
            (uid,),
        ).fetchone()

        if latest["id"] != operation_id:
            raise Conflict("Można usunąć wyłącznie ostatnią operację.")

        db.execute(
            "DELETE FROM operations WHERE id = ? AND user_id = ?",
            (operation_id, uid),
        )