import sqlite3

def do_sql(string, attributes=None, fetch=None):
    con = sqlite3.connect("example.db")
    cursor = con.cursor()
    if attributes:
        cursor.execute(string, attributes)
    else:
        cursor.execute(string)
    if fetch:
        return cursor.fetchall()
    con.commit()
    con.close()