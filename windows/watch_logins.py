import os
import sqlite3
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "honeypot-windows.db")


def get_columns(db_path: str) -> list[str]:
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute("PRAGMA table_info(logins)").fetchall()
        return [r[1] for r in rows]
    finally:
        conn.close()


def get_last_id(db_path: str) -> int:
    conn = sqlite3.connect(db_path)
    try:
        row = conn.execute("SELECT COALESCE(MAX(id), 0) FROM logins").fetchone()
        return int(row[0]) if row else 0
    finally:
        conn.close()


def quote_ident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'


def fetch_new_logins(db_path: str, columns: list[str], last_id: int) -> list:
    col_sql = ", ".join(quote_ident(c) for c in columns)
    conn = sqlite3.connect(db_path)
    try:
        return conn.execute(
            f"SELECT {col_sql} FROM logins WHERE id > ? ORDER BY id ASC",
            (last_id,),
        ).fetchall()
    finally:
        conn.close()


def main() -> None:
    columns = get_columns(DB_PATH)
    last_id = get_last_id(DB_PATH)
    print(
        f"DB: {DB_PATH} | Sutunlar: {columns} | Canli izleme aktif (son id: {last_id}). Yeni SSH girisi bekleniyor...",
        flush=True,
    )

    while True:
        try:
            rows = fetch_new_logins(DB_PATH, columns, last_id)
            for row in rows:
                record = dict(zip(columns, row))
                row_id = record.get("id")
                parts = [f"{k}={v!r}" for k, v in record.items() if k != "id"]
                print(f"[YENI GIRIS] id={row_id} | " + " | ".join(parts), flush=True)
                if row_id is not None:
                    last_id = row_id
            time.sleep(0.5)
        except KeyboardInterrupt:
            print("\nIzleme durduruldu.", flush=True)
            break
        except Exception as exc:
            print(f"[HATA] {exc}", flush=True)
            time.sleep(0.5)


if __name__ == "__main__":
    main()
