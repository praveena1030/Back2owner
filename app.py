from flask import Flask, render_template, request, redirect, session
from werkzeug.utils import secure_filename
import sqlite3
import os

app = Flask(__name__)

app.secret_key = "back2owner_secret"

app.config["UPLOAD_FOLDER"] = "static/uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


def connect_db():
    return sqlite3.connect("back2owner.db")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/lost")
def lost():
    return render_template("lost.html")


@app.route("/found")
def found():
    return render_template("found.html")


# MANAGEMENT LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["admin"] = True
            return redirect("/management")

        return "Invalid username or password!"

    return render_template("login.html")


# MANAGEMENT DASHBOARD
@app.route("/management")
def management():

    if not session.get("admin"):
        return redirect("/login")

    db = connect_db()

    lost_items = db.execute(
        "SELECT * FROM lost_items"
    ).fetchall()

    found_items = db.execute(
        "SELECT * FROM found_items"
    ).fetchall()

    db.close()

    return render_template(
        "management.html",
        lost_items=lost_items,
        found_items=found_items
    )


# LOGOUT
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect("/")


# LOST ITEMS + SEARCH
@app.route("/lost_items")
def lost_items():

    search = request.args.get("search", "")

    db = connect_db()

    if search:

        items = db.execute("""
            SELECT * FROM lost_items
            WHERE category LIKE ?
               OR name LIKE ?
               OR colour LIKE ?
               OR location LIKE ?
               OR description LIKE ?
        """, (
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%"
        )).fetchall()

    else:

        items = db.execute(
            "SELECT * FROM lost_items"
        ).fetchall()

    db.close()

    return render_template(
        "lost_items.html",
        items=items,
        search=search
    )


# FOUND ITEMS + SEARCH
@app.route("/found_items")
def found_items():

    search = request.args.get("search", "")

    db = connect_db()

    if search:

        items = db.execute("""
            SELECT * FROM found_items
            WHERE category LIKE ?
               OR name LIKE ?
               OR colour LIKE ?
               OR location LIKE ?
               OR description LIKE ?
        """, (
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%",
            "%" + search + "%"
        )).fetchall()

    else:

        items = db.execute(
            "SELECT * FROM found_items"
        ).fetchall()

    db.close()

    return render_template(
        "found_items.html",
        items=items,
        search=search
    )


# SMART MATCHING
@app.route("/matches")
def matches():

    db = connect_db()

    lost_items = db.execute(
        "SELECT * FROM lost_items"
    ).fetchall()

    found_items = db.execute(
        "SELECT * FROM found_items"
    ).fetchall()

    db.close()

    matches = []

    for lost in lost_items:

        for found in found_items:

            score = 0

            if lost[2].lower() == found[2].lower():
                score += 40

            if lost[3].lower() == found[3].lower():
                score += 20

            if lost[4].lower() == found[4].lower():
                score += 20

            if lost[1].lower() == found[1].lower():
                score += 20

            if score >= 60:

                matches.append(
                    (lost, found, score)
                )

    return render_template(
        "matches.html",
        matches=matches
    )


# SUBMIT LOST ITEM + IMAGE
@app.route("/submit_lost", methods=["POST"])
def submit_lost():

    image = request.files.get("image")

    image_filename = ""

    if image and image.filename:

        filename = secure_filename(image.filename)

        image_filename = filename

        image.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )

    data = (
        request.form["category"],
        request.form["name"],
        request.form["colour"],
        request.form["location"],
        request.form["date"],
        request.form["time"],
        request.form["description"],
        request.form["private_detail"],
        image_filename
    )

    db = connect_db()

    db.execute("""
        INSERT INTO lost_items
        (category, name, colour, location, date, time,
         description, private_detail, image)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, data)

    db.commit()
    db.close()

    return "Lost item report submitted successfully!"


# SUBMIT FOUND ITEM + IMAGE
@app.route("/submit_found", methods=["POST"])
def submit_found():

    image = request.files.get("image")

    image_filename = ""

    if image and image.filename:

        filename = secure_filename(image.filename)

        image_filename = filename

        image.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )

    data = (
        request.form["category"],
        request.form["name"],
        request.form["colour"],
        request.form["location"],
        request.form["date"],
        request.form["time"],
        request.form["description"],
        image_filename
    )

    db = connect_db()

    db.execute("""
        INSERT INTO found_items
        (category, name, colour, location, date, time,
         description, image)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, data)

    db.commit()
    db.close()

    return "Found item report submitted successfully!"


# CREATE TABLES
if __name__ == "__main__":

    db = connect_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS lost_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            name TEXT,
            colour TEXT,
            location TEXT,
            date TEXT,
            time TEXT,
            description TEXT,
            private_detail TEXT,
            image TEXT
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS found_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            name TEXT,
            colour TEXT,
            location TEXT,
            date TEXT,
            time TEXT,
            description TEXT,
            image TEXT
        )
    """)

    db.commit()
    db.close()

    app.run(host="0.0.0.0", port=5000, debug=True)