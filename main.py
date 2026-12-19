from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import sqlite3, datetime, json

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

conn = sqlite3.connect("logs.db", check_same_thread=False)
conn.execute("""CREATE TABLE IF NOT EXISTS logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT, session_id TEXT, step TEXT, action TEXT, payload TEXT
)""")

class Event(BaseModel):
    session_id: str
    step: str
    action: str
    payload: dict = {}

@app.post("/log")
def log_event(e: Event):
    conn.execute("INSERT INTO logs (ts,session_id,step,action,payload) VALUES (?,?,?,?,?)",
                 (datetime.datetime.now().isoformat(), e.session_id, e.step, e.action, json.dumps(e.payload, ensure_ascii=False)))
    conn.commit()
    return {"ok": True}

@app.get("/export")
def export():
    rows = conn.execute("SELECT ts,session_id,step,action,payload FROM logs").fetchall()
    return {"rows": rows}

@app.get("/")
def root():
    return FileResponse("index.html")