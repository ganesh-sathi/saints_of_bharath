import json
import sqlite3
from pathlib import Path

DB_PATH = Path("data/saints.db")
JSON_PATH = Path("data/saints.json")

def find_json_path():
    for candidate in [Path("data/saints.json"), Path("saints.json")]:
        if candidate.exists():
            return candidate
    return None


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Creates tables and seeds from saints.json if the database is empty."""
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS saints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                date_of_birth TEXT,
                century TEXT,
                dob_note TEXT
            );

            CREATE TABLE IF NOT EXISTS compositions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                saint_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                type TEXT,
                raga TEXT,
                excerpt TEXT NOT NULL,
                FOREIGN KEY (saint_id) REFERENCES saints (id) ON DELETE CASCADE
            );
        """)

        json_path = find_json_path()
        if not json_path:
            conn.commit()
            return

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if isinstance(data, dict):
            saints_list = (
                data["saints"]
                if isinstance(data.get("saints"), list)
                else [
                    {"name": k, **v} if isinstance(v, dict) else {"name": k}
                    for k, v in data.items()
                ]
            )
        elif isinstance(data, list):
            saints_list = data
        else:
            saints_list = []

        for saint in saints_list:
            if not isinstance(saint, dict):
                continue

            saint_name = (
                saint.get("name")
                or saint.get("saint")
                or saint.get("saint_name")
                or saint.get("saintName")
                or saint.get("poet")
            )
            if not saint_name:
                continue

            cur.execute(
                """
                INSERT INTO saints (name, date_of_birth, century, dob_note)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    date_of_birth = COALESCE(excluded.date_of_birth, saints.date_of_birth),
                    century = COALESCE(excluded.century, saints.century),
                    dob_note = COALESCE(excluded.dob_note, saints.dob_note)
                """,
                (
                    saint_name,
                    saint.get("date_of_birth") or saint.get("dob"),
                    saint.get("century"),
                    saint.get("dob_note"),
                ),
            )
            saint_id = cur.execute(
                "SELECT id FROM saints WHERE name = ?", (saint_name,)
            ).fetchone()[0]

            has_composition_fields = any(
                key in saint
                for key in ("composition_title", "title", "name", "raga", "excerpt", "lyrics")
            )
            compositions = [saint] if has_composition_fields else []

            if not compositions:
                for val in saint.values():
                    if isinstance(val, list) and val and isinstance(val[0], dict):
                        compositions = val
                        break

            for comp in compositions:
                if not isinstance(comp, dict):
                    continue

                raw_excerpt = (
                    comp.get("excerpt")
                    or comp.get("lyrics")
                    or comp.get("lines")
                    or comp.get("shloka")
                    or ""
                )
                excerpt_str = (
                    "\n".join(str(line) for line in raw_excerpt)
                    if isinstance(raw_excerpt, list)
                    else str(raw_excerpt)
                )
                title = (
                    comp.get("composition_title")
                    or comp.get("title")
                    or comp.get("name")
                    or "Untitled"
                )

                existing = cur.execute(
                    """
                    SELECT id FROM compositions
                    WHERE saint_id = ? AND title = ? AND excerpt = ?
                    """,
                    (saint_id, title, excerpt_str),
                ).fetchone()
                if existing:
                    continue

                cur.execute(
                    """
                    INSERT INTO compositions (saint_id, title, type, raga, excerpt)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        saint_id,
                        title,
                        comp.get("type") or "Composition",
                        comp.get("raga") or "Unknown",
                        excerpt_str,
                    ),
                )

        conn.commit()
    finally:
        conn.close()


def get_all_saints():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM saints ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_compositions(saint_id=None, search_query="", raga_query=""):
    conn = get_connection()
    query = """
        SELECT c.*, s.name AS saint_name, s.date_of_birth, s.century, s.dob_note
        FROM compositions c
        JOIN saints s ON c.saint_id = s.id
        WHERE 1=1
    """
    params = []

    if saint_id:
        query += " AND c.saint_id = ?"
        params.append(saint_id)

    for term in search_query.split():
        like = f"%{term}%"
        query += " AND (c.title LIKE ? OR c.raga LIKE ? OR c.excerpt LIKE ?)"
        params.extend([like, like, like])

    for term in raga_query.split():
        query += " AND c.raga LIKE ?"
        params.append(f"%{term}%")

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]