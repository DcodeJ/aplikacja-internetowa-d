import sqlite3
from services.errors import Conflict, NotFound
from services.helpers import required, transaction

def listing(db, user_id, q=""):
    rows = db.execute(
        """
        SELECT
            t.id,
            t.title,
            t.author,
            t.year,
            AVG(r.rating) AS average,
            COUNT(r.rating) AS rating_count,
            (
                SELECT rating
                FROM ratings
                WHERE textbook_id = t.id AND user_id = ?
            ) AS my_rating
        FROM textbooks AS t
        LEFT JOIN ratings AS r ON r.textbook_id = t.id
        WHERE t.title LIKE ?
        GROUP BY t.id
        ORDER BY t.title, t.id
        """,
        (user_id, f"%{q}%"),
    ).fetchall()

    result = []
    for row in rows:
        item = dict(row)
        if item["average"] is not None:
            item["average"] = round(item["average"], 2)
        result.append(item)

    return result

def create(db, user_id, data):
    try:
        with db:
            cursor = db.execute(
                """
                INSERT INTO textbooks (user_id, title, author, year)
                VALUES (?, ?, ?, ?)
                """,
                (user_id, data.title, data.author, data.year),
            )
    except sqlite3.IntegrityError as exc:
        raise Conflict(
            "Podręcznik o tym tytule i roku już istnieje.",
            "title",
        ) from exc

    return next(
        item for item in listing(db, user_id)
        if item["id"] == cursor.lastrowid
    )

def rate(db, user_id, textbook_id, data):
    with transaction(db):
        required(
            db,
            "SELECT id FROM textbooks WHERE id = ?",
            (textbook_id,),
        )
        db.execute(
            """
            INSERT INTO ratings (textbook_id, user_id, rating)
            VALUES (?, ?, ?)
            ON CONFLICT(textbook_id, user_id)
            DO UPDATE SET rating = excluded.rating
            """,
            (textbook_id, user_id, data.rating),
        )

    return next(
        item for item in listing(db, user_id)
        if item["id"] == textbook_id
    )

def unrate(db, user_id, textbook_id):
    with transaction(db):
        cursor = db.execute(
            """
            DELETE FROM ratings
            WHERE textbook_id = ? AND user_id = ?
            """,
            (textbook_id, user_id),
        )
        if cursor.rowcount == 0:
            raise NotFound("Nie masz oceny tej pozycji.")

def summary(db, user_id):
    ranked = [
        item for item in listing(db, user_id)
        if item["rating_count"] >= 2
    ]
    return sorted(
        ranked,
        key=lambda item: (-item["average"], item["id"]),
    )