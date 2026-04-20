from functools import wraps
import os
import sqlite3

from flask import Flask, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")

app = Flask(__name__)
app.config["SECRET_KEY"] = "cambia-esta-clave-secreta"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            price TEXT NOT NULL,
            eta TEXT NOT NULL
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            pickup_address TEXT NOT NULL,
            delivery_address TEXT NOT NULL,
            service_type TEXT NOT NULL,
            details TEXT,
            status TEXT NOT NULL DEFAULT 'Pendiente',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.commit()

    user = db.execute("SELECT id FROM users WHERE username = ?", ("admin",)).fetchone()
    if user is None:
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("admin", generate_password_hash("admin123")),
        )

    service_count = db.execute("SELECT COUNT(*) AS total FROM services").fetchone()["total"]
    if service_count == 0:
        db.executemany(
            "INSERT INTO services (name, description, price, eta) VALUES (?, ?, ?, ?)",
            [
                (
                    "Mensajeria Express",
                    "Entregas urgentes de documentos, sobres y paquetes pequenos dentro de la ciudad.",
                    "$12.000 COP",
                    "30 a 60 minutos",
                ),
                (
                    "Ruta Empresarial",
                    "Recojida y distribucion programada para oficinas, comercios y despachos diarios.",
                    "Desde $45.000 COP",
                    "Mismo dia",
                ),
                (
                    "Pago Contraentrega",
                    "Cobro y confirmacion de entregas con soporte para comercios y tiendas virtuales.",
                    "$18.000 COP",
                    "2 a 4 horas",
                ),
                (
                    "Mudanza Ligera",
                    "Traslado de cajas, equipos pequenos y encargos especiales en zonas urbanas.",
                    "Desde $35.000 COP",
                    "Segun distancia",
                ),
            ],
        )

    db.commit()


def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(**kwargs)

    return wrapped_view


@app.before_request
def load_logged_in_user():
    user_id = session.get("user_id")
    if user_id is None:
        g.user = None
    else:
        g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


@app.route("/")
def home():
    services = get_db().execute("SELECT * FROM services ORDER BY id").fetchall()
    return render_template("home.html", services=services)


@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    services = db.execute("SELECT * FROM services ORDER BY id").fetchall()
    requests = db.execute(
        "SELECT * FROM requests ORDER BY datetime(created_at) DESC, id DESC"
    ).fetchall()
    return render_template("dashboard.html", services=services, requests=requests)


@app.route("/solicitudes", methods=("POST",))
def create_request():
    customer_name = request.form["customer_name"].strip()
    phone = request.form["phone"].strip()
    pickup_address = request.form["pickup_address"].strip()
    delivery_address = request.form["delivery_address"].strip()
    service_type = request.form["service_type"].strip()
    details = request.form["details"].strip()

    if not all([customer_name, phone, pickup_address, delivery_address, service_type]):
        flash("Completa todos los campos obligatorios de la solicitud.", "error")
        return redirect(url_for("home") + "#solicitudes")

    db = get_db()
    db.execute(
        """
        INSERT INTO requests (
            customer_name, phone, pickup_address, delivery_address, service_type, details
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (customer_name, phone, pickup_address, delivery_address, service_type, details),
    )
    db.commit()

    flash("Solicitud registrada correctamente. Nuestro equipo te contactara pronto.", "success")
    return redirect(url_for("home") + "#solicitudes")


@app.route("/login", methods=("GET", "POST"))
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"]
        error = None

        user = get_db().execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()

        if user is None or not check_password_hash(user["password_hash"], password):
            error = "Usuario o contrasena incorrectos."

        if error is None:
            session.clear()
            session["user_id"] = user["id"]
            flash("Bienvenido al panel operativo.", "success")
            return redirect(url_for("dashboard"))

        flash(error, "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesion cerrada correctamente.", "success")
    return redirect(url_for("home"))


with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(debug=True)
