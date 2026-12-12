
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Connect to the database
def get_db():
    conn = sqlite3.connect("contacts.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create the contacts table automatically
def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            address TEXT
        )
    """)

    conn.commit()
    conn.close()


# Homepage: Display and search contacts
@app.route("/")
def home():
    search = request.args.get("search", "").strip()

    conn = get_db()

    if search:
        contacts = conn.execute("""
            SELECT * FROM contacts
            WHERE name LIKE ?
            OR phone LIKE ?
            OR email LIKE ?
            OR address LIKE ?
            ORDER BY name
        """, tuple([f"%{search}%"] * 4)).fetchall()
    else:
        contacts = conn.execute(
            "SELECT * FROM contacts ORDER BY name"
        ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        contacts=contacts,
        search=search
    )


# Add a contact
@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"].strip()
    phone = request.form["phone"].strip()
    email = request.form["email"].strip()
    address = request.form["address"].strip()

    if not name:
        return "Name is required.", 400

    conn = get_db()

    conn.execute("""
        INSERT INTO contacts (name, phone, email, address)
        VALUES (?, ?, ?, ?)
    """, (name, phone, email, address))

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# View a contact
@app.route("/view/<int:id>")
def view(id):
    conn = get_db()

    contact = conn.execute(
        "SELECT * FROM contacts WHERE id = ?", (id,)
    ).fetchone()

    conn.close()

    if contact is None:
        return "Contact not found.", 404

    return render_template("view.html", contact=contact)


# Edit a contact
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    conn = get_db()

    contact = conn.execute(
        "SELECT * FROM contacts WHERE id = ?", (id,)
    ).fetchone()

    if contact is None:
        conn.close()
        return "Contact not found.", 404

    if request.method == "POST":
        name = request.form["name"].strip()
        phone = request.form["phone"].strip()
        email = request.form["email"].strip()
        address = request.form["address"].strip()

        if not name:
            conn.close()
            return "Name is required.", 400

        conn.execute("""
            UPDATE contacts
            SET name = ?, phone = ?, email = ?, address = ?
            WHERE id = ?
        """, (name, phone, email, address, id))

        conn.commit()
        conn.close()

        return redirect(url_for("home"))

    conn.close()

    return render_template("edit.html", contact=contact)


# Delete a contact
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    conn = get_db()

    conn.execute(
        "DELETE FROM contacts WHERE id = ?", (id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
