import json
import socket
import sqlite3

HOST = "0.0.0.0"
PORT = 9000
DB_PATH = "honeypot-windows.db"

create_database_sql = """
CREATE TABLE IF NOT EXISTS "logins" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT,
    "username" TEXT DEFAULT '',
    "password" TEXT DEFAULT '',
    "host" TEXT DEFAULT '',
    "processed" INTEGER DEFAULT 0,
    "when" DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

insert_sql = "INSERT INTO logins (username, password, host) VALUES (?, ?, ?);"


def init_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(create_database_sql)
    conn.commit()
    return conn


def insert_login(conn, username, password, host):
    cursor = conn.cursor()
    cursor.execute(insert_sql, (username, password, host))
    conn.commit()
    cursor.close()


def start_server():
    conn = init_db(DB_PATH)

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)

    try:
        while True:
            client, address = server.accept()
            with client:
                line = client.makefile("rb").readline(4096)
                if not line:
                    continue

                record = json.loads(line.decode("utf-8"))
                username = record.get("username", "")
                password = record.get("password", "")
                host = record.get("host", address[0])

                insert_login(conn, username, password, host)
    finally:
        conn.close()
        server.close()


if __name__ == "__main__":
    start_server()