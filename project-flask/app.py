"""
My Buildathon 2 project (Flask)
TODO: change this line to your project name

Run (terminal inside the project-flask folder):
    python app.py
Then open http://127.0.0.1:8000   (Ctrl+C to stop)

This boilerplate already works: a home page with a form that adds items to a list,
plus an About page. Replace the example parts with YOUR idea.

Folders:
    templates/   your HTML pages (base.html = the shared layout)
    static/      your CSS (and images)
"""

import os
import sqlite3
from functools import wraps

from flask import (
    Flask, render_template, request, redirect,
    url_for, flash, session, jsonify
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY", "darkzone-development-key-change-this"
)

DB_PATH = os.path.join(app.instance_path, "gamezone.db")


# ---------- DATABASE ----------

def get_db():
    os.makedirs(app.instance_path, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    db.commit()
    db.close()


init_db()


# ---------- USER HELPERS ----------

def current_user():
    user_id = session.get("user_id")

    if not user_id:
        return None

    db = get_db()
    user = db.execute(
        "SELECT id, username FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()
    db.close()

    return user


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if not current_user():
            flash("Please login first.", "error")
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# ---------- HOME ----------

@app.route("/")
def home():
    return render_template("index.html")


# ---------- REGISTER ----------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please fill in all fields.", "error")

        elif len(username) < 3 or len(username) > 20:
            flash("Username must contain 3 to 20 characters.", "error")

        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")

        else:
            db = get_db()

            try:
                db.execute(
                    "INSERT INTO users (username, password) VALUES (?, ?)",
                    (username, generate_password_hash(password))
                )
                db.commit()
                flash("Account created! Please login.", "success")
                return redirect(url_for("login"))

            except sqlite3.IntegrityError:
                flash("Username already exists.", "error")

            finally:
                db.close()

    return render_template("register.html")


# ---------- LOGIN ----------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()
        db.close()

        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["id"]

            flash("Welcome to DARKZONE!", "success")
            return redirect(url_for("home"))

        flash("Invalid username or password.", "error")

    return render_template("login.html")


# ---------- LOGOUT ----------

@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("home"))


# ---------- GAME ----------

@app.route("/game")
@login_required
def game():
    return render_template("game.html")


# ---------- SAVE SCORE ----------

@app.route("/api/score", methods=["POST"])
def save_score():

    user = current_user()

    if not user:
        return jsonify({"error": "Please login first."}), 401

    data = request.get_json(silent=True) or {}
    score = data.get("score")

    if type(score) is not int or not 0 <= score <= 100000:
        return jsonify({"error": "Invalid score."}), 400

    db = get_db()

    db.execute(
        "INSERT INTO scores (user_id, score) VALUES (?, ?)",
        (user["id"], score)
    )

    db.commit()
    db.close()

    return jsonify({"message": "Score saved successfully!"})


# ---------- PROFILE ----------

@app.route("/profile")
@login_required
def profile():

    user = current_user()

    db = get_db()

    result = db.execute("""
        SELECT COUNT(*) AS games_played,
               COALESCE(MAX(score), 0) AS best_score
        FROM scores
        WHERE user_id = ?
    """, (user["id"],)).fetchone()

    db.close()

    return render_template(
        "profile.html",
        user=user,
        games_played=result["games_played"],
        best_score=result["best_score"]
    )


# ---------- LEADERBOARD ----------

@app.route("/leaderboard")
def leaderboard():

    db = get_db()

    players = db.execute("""
        SELECT users.username,
               MAX(scores.score) AS best_score
        FROM users
        JOIN scores ON users.id = scores.user_id
        GROUP BY users.id
        ORDER BY best_score DESC, users.username ASC
        LIMIT 20
    """).fetchall()

    db.close()

    return render_template(
        "leaderboard.html",
        players=players
    )


# ---------- START SERVER ----------

if __name__ == "__main__":
    app.run(debug=True, port=8000)

