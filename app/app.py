from flask import Flask
from bp_tasks import bp as bp_task
from bp_auth import bp as bp_auth
import sqlite3

def init_db():
    con = sqlite3.connect("instance/example.db")
    cursor = con.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS user (id INTEGER PRIMARY KEY , username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL)")
    cursor.execute("CREATE TABLE IF NOT EXISTS tasks (user_id INTEGER, id INTEGER PRIMARY KEY, title TEXT NOT NULL, priority TEXT NOT NULL, deadline TEXT, is_done INTEGER DEFAULT 0, FOREIGN KEY (user_id) REFERENCES user (id))")
    con.commit()
    con.close()

def create_app():
    init_db()
    app = Flask(__name__)
    app.config['SECRET_KEY']="Oh no, Cisco Packet Tracer"
    app.register_blueprint(bp_auth)
    app.register_blueprint(bp_task)
    return app

app = create_app()
if __name__ == "__main__":
    app.run(debug=True)