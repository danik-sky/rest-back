import sqlite3

def do_sql(string, attributes=None, fetch=None):
    con = sqlite3.connect("example.db")
    cursor = con.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS user (id INTEGER PRIMARY KEY , username TEXT NOT NULL, password_hash TEXT NOT NULL)")
    cursor.execute("CREATE TABLE IF NOT EXISTS tasks (user_id INTEGER, id INTEGER PRIMARY KEY, title TEXT NOT NULL, priority TEXT NOT NULL, deadline TEXT, is_done INTEGER DEFAULT 0, FOREIGN KEY (user_id) REFERENCES user (id))")
    cursor = con.cursor()
    if attributes:
        cursor.execute(string, attributes)
    else:
        cursor.execute(string)
    if fetch:
        return cursor.fetchall()
    con.commit()
    con.close()