import sqlite3
from datetime import date
from flask import Flask, g, jsonify, request

DB_PATH = "jobs.db"
STATUSES = ["Wishlist", "Applied", "Interview", "Offer", "Rejected"]

app = Flask(__name__, static_folder="static", static_url_path="")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config.get("DB_PATH", DB_PATH))
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(app.config.get("DB_PATH", DB_PATH))
    db.execute(
        """CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Applied',
            applied_on TEXT NOT NULL,
            notes TEXT DEFAULT ''
        )"""
    )
    db.commit()
    db.close()


def validate(data, partial=False):
    errors = {}
    for field in ("company", "role"):
        if not partial or field in data:
            if not str(data.get(field, "")).strip():
                errors[field] = "required"
    if "status" in data and data["status"] not in STATUSES:
        errors["status"] = "must be one of " + ", ".join(STATUSES)
    return errors


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/api/applications")
def list_applications():
    status = request.args.get("status")
    query = "SELECT * FROM applications"
    params = []
    if status:
        query += " WHERE status = ?"
        params.append(status)
    query += " ORDER BY applied_on DESC, id DESC"
    rows = get_db().execute(query, params).fetchall()
    return jsonify([dict(r) for r in rows])


@app.post("/api/applications")
def create_application():
    data = request.get_json(silent=True) or {}
    errors = validate(data)
    if errors:
        return jsonify(errors=errors), 400
    db = get_db()
    cur = db.execute(
        "INSERT INTO applications (company, role, status, applied_on, notes) VALUES (?, ?, ?, ?, ?)",
        (
            data["company"].strip(),
            data["role"].strip(),
            data.get("status", "Applied"),
            data.get("applied_on") or date.today().isoformat(),
            data.get("notes", ""),
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM applications WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201


@app.put("/api/applications/<int:app_id>")
def update_application(app_id):
    data = request.get_json(silent=True) or {}
    errors = validate(data, partial=True)
    if errors:
        return jsonify(errors=errors), 400
    db = get_db()
    row = db.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    merged = {k: data.get(k, row[k]) for k in ("company", "role", "status", "applied_on", "notes")}
    db.execute(
        "UPDATE applications SET company=?, role=?, status=?, applied_on=?, notes=? WHERE id=?",
        (merged["company"], merged["role"], merged["status"], merged["applied_on"], merged["notes"], app_id),
    )
    db.commit()
    row = db.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
    return jsonify(dict(row))


@app.delete("/api/applications/<int:app_id>")
def delete_application(app_id):
    db = get_db()
    cur = db.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify(error="not found"), 404
    return "", 204


@app.get("/api/stats")
def stats():
    rows = get_db().execute("SELECT status, COUNT(*) AS n FROM applications GROUP BY status").fetchall()
    counts = {s: 0 for s in STATUSES}
    counts.update({r["status"]: r["n"] for r in rows})
    return jsonify(total=sum(counts.values()), by_status=counts)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
