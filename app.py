from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3, subprocess, platform, re, time
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-for-local-use"
DB_PATH = Path(__file__).with_name("network.db")

def db():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with db() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            ip TEXT NOT NULL UNIQUE,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        con.execute("""CREATE TABLE IF NOT EXISTS checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            response_ms REAL,
            checked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(device_id) REFERENCES devices(id)
        )""")

def valid_ip(value):
    # Accept IPv4 literals only; no hostnames or arbitrary command input.
    parts = value.strip().split(".")
    if len(parts) != 4:
        return False
    try:
        return all(0 <= int(p) <= 255 and str(int(p)) == p for p in parts)
    except ValueError:
        return False

def ping(ip):
    count_flag = "-n" if platform.system().lower() == "windows" else "-c"
    cmd = ["ping", count_flag, "1", ip]
    started = time.perf_counter()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=3)
        elapsed = round((time.perf_counter() - started) * 1000, 2)
        return ("Online", elapsed) if result.returncode == 0 else ("Offline", None)
    except (subprocess.TimeoutExpired, OSError):
        return "Offline", None

@app.route("/")
def index():
    with db() as con:
        devices = con.execute("""
            SELECT d.*,
              (SELECT status FROM checks WHERE device_id=d.id ORDER BY id DESC LIMIT 1) AS status,
              (SELECT response_ms FROM checks WHERE device_id=d.id ORDER BY id DESC LIMIT 1) AS response_ms,
              (SELECT checked_at FROM checks WHERE device_id=d.id ORDER BY id DESC LIMIT 1) AS checked_at
            FROM devices d ORDER BY d.id DESC
        """).fetchall()
        total = len(devices)
        online = sum(1 for d in devices if d["status"] == "Online")
    return render_template("index.html", devices=devices, total=total, online=online)

@app.post("/devices")
def add_device():
    name = request.form.get("name", "").strip()
    ip = request.form.get("ip", "").strip()
    if not name or not valid_ip(ip):
        flash("Enter a device name and a valid IPv4 address.", "error")
        return redirect(url_for("index"))
    try:
        with db() as con:
            con.execute("INSERT INTO devices(name, ip) VALUES (?, ?)", (name, ip))
        flash("Device added. Run a check to see its status.", "success")
    except sqlite3.IntegrityError:
        flash("That IP address is already in the list.", "error")
    return redirect(url_for("index"))

@app.post("/check/<int:device_id>")
def check_device(device_id):
    with db() as con:
        device = con.execute("SELECT * FROM devices WHERE id=?", (device_id,)).fetchone()
        if not device:
            flash("Device not found.", "error")
            return redirect(url_for("index"))
        status, ms = ping(device["ip"])
        con.execute("INSERT INTO checks(device_id,status,response_ms) VALUES (?,?,?)",
                    (device_id, status, ms))
    flash(f'{device["name"]}: {status}' + (f" ({ms} ms)" if ms else ""), "success")
    return redirect(url_for("index"))

@app.post("/delete/<int:device_id>")
def delete_device(device_id):
    with db() as con:
        con.execute("DELETE FROM checks WHERE device_id=?", (device_id,))
        con.execute("DELETE FROM devices WHERE id=?", (device_id,))
    flash("Device removed.", "success")
    return redirect(url_for("index"))

@app.route("/history/<int:device_id>")
def history(device_id):
    with db() as con:
        device = con.execute("SELECT * FROM devices WHERE id=?", (device_id,)).fetchone()
        checks = con.execute("SELECT * FROM checks WHERE device_id=? ORDER BY id DESC LIMIT 30",
                             (device_id,)).fetchall()
    if not device:
        return redirect(url_for("index"))
    return render_template("history.html", device=device, checks=checks)

@app.route("/networking")
def networking():
    return render_template("networking.html")

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
