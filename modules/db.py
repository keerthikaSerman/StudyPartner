import sqlite3
import config

def run(sql, args=()):
    con = sqlite3.connect(config.BASE_DIR / "studypartner.db")
    with con:
        con.execute("CREATE TABLE IF NOT EXISTS events(ts TEXT DEFAULT CURRENT_TIMESTAMP,"
                    "kind TEXT, subject TEXT, topic TEXT, score INT, total INT)")
        rows = con.execute(sql, args).fetchall()
    con.close()
    return rows

def log(kind, subject="", topic="", score=None, total=None):
    run("INSERT INTO events(kind,subject,topic,score,total) VALUES(?,?,?,?,?)",
        (kind, subject, topic, score, total))
