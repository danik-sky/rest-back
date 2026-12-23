import sqlite3

class Database:
    def __init__(self):
        self.con = None
    def __enter__(self):
        self.con = sqlite3.connect("instance/example.db")
        return self
    def do_sql(self, string, attributes=None, fetch=None):
        cursor = self.con.cursor()
        if attributes:
            cursor.execute(string, attributes)
        else:
            cursor.execute(string)
        if fetch:
            return cursor.fetchall()
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.con.commit()
        self.con.close()