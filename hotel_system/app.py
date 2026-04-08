import os
from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "secret123")

from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


def init_db():
    conn = sqlite3.connect("bookings.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            name TEXT,
            email TEXT,
            room TEXT
        )
    """)
    conn.commit()
    conn.close()


init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/book", methods=["POST"])
def book():
    session["name"] = request.form.get("name")
    session["email"] = request.form.get("email")
    session["room"] = request.form.get("room")
    return render_template("payment.html")


@app.route("/pay", methods=["POST"])
def pay():
    name = session.get("name")
    email = session.get("email")
    room = session.get("room")

    if not name or not email or not room:
        return redirect("/")

    conn = sqlite3.connect("bookings.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO bookings (name, email, room) VALUES (?, ?, ?)",
        (name, email, room)
    )
    conn.commit()
    conn.close()

    return redirect("/success")


@app.route("/success")
def success():
    return render_template("success.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "admin":
            session["admin"] = True
            return redirect("/admin")

    return render_template("login.html")


@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect("/login")

    conn = sqlite3.connect("bookings.db")
    c = conn.cursor()
    c.execute("SELECT * FROM bookings")
    data = c.fetchall()
    conn.close()

    return render_template("admin.html", data=data)


@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
