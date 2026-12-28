from fastapi import FastAPI
from fastapi import Form
from fastapi.responses import HTMLResponse
from fastapi.responses import RedirectResponse
import sqlite3
import datetime

app=FastAPI()

def init_db():
    conn=sqlite3.connect("blog.db")
    cursor=conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT,body TEXT NOT NULL)")
    conn.commit()
    conn.close()

init_db()

@app.get("/", response_class=HTMLResponse)
def home_pg():
    with open("index.html","r",encoding="utf-8") as f:
        text=f.read()
    conn=sqlite3.connect("blog.db")
    conn.row_factory=sqlite3.Row
    cursor=conn.cursor()
    cursor.execute("SELECT id,body FROM posts ORDER BY id DESC")
    rows=cursor.fetchall()
    conn.close()
    s=''
    for row in rows:
        s+=f"<p>{row['body']}</p>"
    return text.replace("</body>",f"{s}</body>")

@app.post("/add")
def post_pg(txt:str=Form(...)):
    conn=sqlite3.connect("blog.db")
    cursor=conn.cursor()
    cursor.execute("INSERT INTO posts(body) VALUES(?)",(txt,))
    conn.commit()
    conn.close()
    return RedirectResponse("/",status_code=303)