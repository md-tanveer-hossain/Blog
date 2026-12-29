import os
from dotenv import load_dotenv
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse, RedirectResponse
import libsql_client

load_dotenv()
url = os.getenv("TURSO_DB_URL")
auth_token = os.getenv("TURSO_AUTH_TOKEN")
client = libsql_client.create_client_sync(url=url, auth_token=auth_token)

app = FastAPI()


def init_db():
    client.execute(
        "CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL)"
    )


init_db()


@app.get("/", response_class=HTMLResponse)
def home_pg():
    with open("index.html", "r", encoding="utf-8") as f:
        text = f.read()
    rs = client.execute("SELECT id, body FROM posts ORDER BY id DESC")
    s = ""
    for row in rs.rows:
        s += f"<p>{row['body']}</p><form method='post' action='/delete/{row['id']}'> <button type='submit'>Delete</button></form>"
    return text.replace("</body>", f"{s}</body>")


@app.post("/add")
def post_pg(txt: str = Form(...)):
    client.execute("INSERT INTO posts(body) VALUES(?)", [txt])
    return RedirectResponse("/", status_code=303)

@app.post("/delete/{post_id}")
def delete_post(post_id:int):
    client.execute("DELETE FROM posts WHERE id=(?)",(post_id,))
    return RedirectResponse("/", status_code=303)
