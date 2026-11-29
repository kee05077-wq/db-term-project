import os

import mysql.connector

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "instagram"),
}


def connect():
    return mysql.connector.connect(**DB_CONFIG)


def query(sql, params=(), one=False):
    """Run a SELECT and return rows as dicts."""
    conn = connect()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows
    finally:
        conn.close()


def execute(sql, params=()):
    """Run an INSERT / UPDATE / DELETE, commit, and return lastrowid."""
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()

# Bonus: Transaction for post and photo location insertion
def create_post_with_location(
    author_id, image_path, caption,
    latitude=None, longitude=None, taken_at=None
):
    conn = connect()

    try:
        conn.start_transaction()
        cur = conn.cursor()

        # 1. Insert a new post
        cur.execute(
            """
            INSERT INTO Post (author_id, image_path, caption)
            VALUES (%s, %s, %s)
            """,
            (author_id, image_path, caption)
        )

        post_id = cur.lastrowid

        # 2. Insert optional photo location
        if any(v is not None for v in
               (latitude, longitude, taken_at)):

            if any(v is None for v in
                   (latitude, longitude, taken_at)):
                raise ValueError("Incomplete location information")

            cur.execute(
                """
                INSERT INTO PhotoLocation
                    (post_id, latitude, longitude, taken_at)
                VALUES (%s, %s, %s, %s)
                """,
                (post_id, latitude, longitude, taken_at)
            )

        # 3. Commit both operations
        conn.commit()
        return post_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
