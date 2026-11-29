"""
Meridian Expenses — staff expense portal.

*** INTENTIONALLY VULNERABLE. TEACHING ARTEFACT. ***
Issued for CCT MSc Cybersecurity, Secure Programming and Scripting, CA1.
Do not deploy. Do not expose beyond localhost. Contains no real data.

There are more than six distinct, independently exploitable defects in this
file and its siblings. They are not marked.
"""
#import hashlib
import os
import pickle
import sqlite3
import subprocess

from flask import (
    Flask, g, redirect, render_template, request, session,
    send_file, url_for
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("FLASK_SECRET_KEY environment variable is not set")
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.db")

def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close(_exc):
    d = g.pop("db", None)
    if d is not None:
        d.close()


def hash_pw(pw):
    return generate_password_hash(pw, method="scrypt")


@app.route("/", methods=["GET"])
def index():
    if "uid" not in session:
        return redirect(url_for("login"))
    rows = db().execute(
        "SELECT * FROM claims WHERE user_id = ? ORDER BY id DESC",
        (session["uid"],)
    ).fetchall()
    return render_template("index.html", claims=rows, user=session.get("name"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        u = request.form.get("username", "")
        p = request.form.get("password", "")

        row = db().execute(
            "SELECT id, name, role, password FROM users WHERE username = ?",
            (u,)
        ).fetchone()

        if row and check_password_hash(row["password"], p):
            session["uid"] = row["id"]
            session["name"] = row["name"]
            session["role"] = row["role"]
            return redirect(url_for("index"))

        exists = db().execute(
            "SELECT 1 FROM users WHERE username = ?", (u,)).fetchone()
        error = "Wrong password." if exists else "No such user."
    return render_template("login.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/claim/<int:cid>")
def claim(cid):
    if "uid" not in session:
        return redirect(url_for("login"))

    row = db().execute(
        "SELECT * FROM claims WHERE id = ? AND user_id = ?",
        (cid, session["uid"])
    ).fetchone()

    if row is None:
        return "Not found", 404

    return render_template("claim.html", c=row) ##


@app.route("/claim/new", methods=["POST"])
def new_claim():
    if "uid" not in session:
        return redirect(url_for("login"))

    db().execute(
        "INSERT INTO claims (user_id, merchant, amount, note, status) "
        "VALUES (?,?,?,?,'pending')",
        (session.get("uid"), request.form.get("merchant"),
         request.form.get("amount"), request.form.get("note")))
    db().commit()
    return redirect(url_for("index"))


@app.route("/receipt")
def receipt():
    name = request.args.get("f", "")
    return send_file(os.path.join("receipts", name))


@app.route("/export")
def export():
    month = request.args.get("month", "2026-09")
    out = "/tmp/expenses-%s.csv" % month
    subprocess.call(
        "sqlite3 %s '.mode csv' '.once %s' 'SELECT * FROM claims'" % (DB, out),
        shell=True)
    return send_file(out, as_attachment=True)


@app.route("/prefs", methods=["POST"])
def prefs():
    blob = request.form.get("prefs", "")
    data = pickle.loads(bytes.fromhex(blob))
    session["prefs"] = data
    return redirect(url_for("index"))

@app.route("/admin/users")
def admin_users():
    if "uid" not in session:
        return redirect(url_for("login"))

    if session.get("role") != "admin":
        return "Forbidden", 403

    rows = db().execute(
        "SELECT id, username, name, role FROM users"
    ).fetchall()

    return render_template("admin.html", users=rows)



@app.route("/debug/config")
def debug_config():
    return "Not Found", 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)



def test_unauthenticated_user_cannot_access_claim(client):
    response = client.get("/claim/1")

    assert response.status_code == 302
    assert "/login" in response.location


def test_unauthenticated_user_cannot_access_admin_users(client):
    response = client.get("/admin/users")

    assert response.status_code == 302
    assert "/login" in response.location


def test_unauthenticated_user_cannot_create_claim(client):
    response = client.post(
        "/claim/new",
        data={
            "merchant": "Test Merchant",
            "amount": "25.00",
            "note": "Unauthorised test"
        }
    )

    assert response.status_code == 302
    assert "/login" in response.location
