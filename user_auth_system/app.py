from flask import Flask, render_template, request, redirect, session
import mysql.connector
import hashlib

app = Flask(__name__)
app.secret_key = "secret123"

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="user_auth_db"
    )

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def login_required():
    if "user_id" not in session:
        return False
    return True


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = hash_password(request.form["password"])

        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, password)
            )
            conn.commit()
        except:
            return "Username already exists!"
        finally:
            cursor.close()
            conn.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = hash_password(request.form["password"])

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM users WHERE username=%s AND password=%s",
            (username, password)
        )

        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session["user_id"] = user["id"]
            return redirect("/dashboard")
        else:
            return "Invalid username or password"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if not login_required():
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM notes WHERE user_id=%s",
        (session["user_id"],)
    )
    notes = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("dashboard.html", notes=notes)


@app.route("/add", methods=["GET", "POST"])
def add_note():
    if not login_required():
        return redirect("/login")

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO notes (user_id, title, content) VALUES (%s, %s, %s)",
            (session["user_id"], title, content)
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_note.html")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_note(id):
    if not login_required():
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        title = request.form["title"]
        content = request.form["content"]

        cursor.execute(
            "UPDATE notes SET title=%s, content=%s WHERE id=%s AND user_id=%s",
            (title, content, id, session["user_id"])
        )

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/dashboard")

    cursor.execute(
        "SELECT * FROM notes WHERE id=%s AND user_id=%s",
        (id, session["user_id"])
    )
    note = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("edit_note.html", note=note)


@app.route("/delete/<int:id>")
def delete_note(id):
    if not login_required():
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM notes WHERE id=%s AND user_id=%s",
        (id, session["user_id"])
    )

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/dashboard")



@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)



