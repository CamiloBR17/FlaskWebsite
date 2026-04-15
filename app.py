# ------------------------------------------------------------
# Nombre del proyecto: Sitio web con Flask y SQLite
# Descripción: Aplicación web con registro, inicio de sesión
# y página principal con una noticia reciente de ciberataque.
# ------------------------------------------------------------

from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "clave_secreta_segura"

DATABASE = "users.db"


# ------------------------------------------------------------
# Función para crear la base de datos y tabla de usuarios
# ------------------------------------------------------------
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ------------------------------------------------------------
# Ruta principal
# ------------------------------------------------------------
@app.route("/")
def index():
    return redirect(url_for("login"))


# ------------------------------------------------------------
# Registro de usuarios
# ------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        if not username or not password:
            flash("Todos los campos son obligatorios.")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, hashed_password)
            )
            conn.commit()
            conn.close()

            flash("Usuario registrado correctamente. Ahora inicia sesión.")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("Ese nombre de usuario ya existe. Elige otro.")
            return redirect(url_for("register"))

    return render_template("register.html")


# ------------------------------------------------------------
# Inicio de sesión
# ------------------------------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[2], password):
            session["username"] = username
            return redirect(url_for("home"))
        else:
            flash("Usuario o contraseña incorrectos.")
            return redirect(url_for("login"))

    return render_template("login.html")


# ------------------------------------------------------------
# Página principal después del login
# ------------------------------------------------------------
@app.route("/home")
def home():
    if "username" in session:
        return render_template("home.html", username=session["username"])
    return redirect(url_for("login"))


# ------------------------------------------------------------
# Cerrar sesión
# ------------------------------------------------------------
@app.route("/logout")
def logout():
    session.pop("username", None)
    flash("Has cerrado sesión correctamente.")
    return redirect(url_for("login"))


# ------------------------------------------------------------
# Ejecutar la aplicación
# ------------------------------------------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0")