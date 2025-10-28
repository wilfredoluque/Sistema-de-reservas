from flask import Flask, request, redirect, render_template, url_for, flash, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'UnaClaveSecreta'

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        contrasena = request.form["contrasena"]
        with sqlite3.connect("reservas.db") as conn:
            conn.row_factory = sqlite3.Row
            user = conn.execute("SELECT * FROM usuarios WHERE email=? AND contrasena=?", (email, contrasena)).fetchone()
        if user:
            session["usuario"] = user["nombre"]
            flash(f"Bienvenido {user['nombre']}", "success")
            return redirect(url_for("reservas"))
        else:
            flash("Credenciales incorrectas", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("usuario", None)
    flash("Sesión cerrada correctamente", "info")
    return redirect(url_for("login"))

# ---------------------------------------
@app.route("/")
def index():
    if "usuario" not in session:
        return redirect(url_for("login"))
    return redirect(url_for('reservas'))

# ---------------- USUARIOS ----------------
@app.route("/usuarios")
def usuarios():
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.row_factory = sqlite3.Row
        usuarios = conn.execute('SELECT * FROM usuarios').fetchall()
    return render_template('usuarios.html', usuarios=usuarios)

@app.route("/usuario/nuevo", methods=['GET','POST'])
def nuevo_usuario():
    if "usuario" not in session:
        return redirect(url_for("login"))
    if request.method == 'POST':
        nombre = request.form['nombre']
        email = request.form['email']
        contrasena = request.form['contrasena']
        rol = request.form['rol']
        with sqlite3.connect("reservas.db") as conn:
            conn.execute("INSERT INTO usuarios(nombre, email, contrasena, rol) VALUES (?,?,?,?)",
                        (nombre, email, contrasena, rol))
        flash('Usuario agregado correctamente','success')
        return redirect(url_for('usuarios'))
    return render_template('form_usuario.html')

@app.route("/usuario/eliminar/<int:id>")
def eliminar_usuario(id):
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.execute("DELETE FROM usuarios WHERE id=?", (id,))
    flash('Usuario eliminado correctamente', 'success')
    return redirect(url_for('usuarios'))

@app.route("/usuario/editar/<int:id>", methods=['GET','POST'])
def editar_usuario(id):
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.row_factory = sqlite3.Row
        usuario = conn.execute("SELECT * FROM usuarios WHERE id=?", (id,)).fetchone()
        if request.method == 'POST':
            nombre = request.form['nombre']
            email = request.form['email']
            contrasena = request.form['contrasena']
            rol = request.form['rol']
            conn.execute("UPDATE usuarios SET nombre=?, email=?, contrasena=?, rol=? WHERE id=?",
                        (nombre, email, contrasena, rol, id))
            flash('Usuario actualizado correctamente', 'success')
            return redirect(url_for('usuarios'))
    return render_template('form_usuario.html', usuario=usuario)

# ---------------- SERVICIOS ----------------
@app.route("/servicios")
def servicios():
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.row_factory = sqlite3.Row
        servicios = conn.execute('SELECT * FROM servicios').fetchall()
    return render_template('servicios.html', servicios=servicios)

@app.route("/servicio/nuevo", methods=['GET','POST'])
def nuevo_servicio():
    if "usuario" not in session:
        return redirect(url_for("login"))
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        precio = request.form['precio']
        with sqlite3.connect("reservas.db") as conn:
            conn.execute("INSERT INTO servicios(nombre, descripcion, precio) VALUES (?,?,?)",
                        (nombre, descripcion, precio))
        flash('Servicio agregado correctamente','success')
        return redirect(url_for('servicios'))
    return render_template('form_servicios.html')

@app.route("/servicio/eliminar/<int:id>")
def eliminar_servicio(id):
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.execute("DELETE FROM servicios WHERE id=?", (id,))
    flash('Servicio eliminado correctamente','success')
    return redirect(url_for('servicios'))

@app.route("/servicio/editar/<int:id>", methods=['GET','POST'])
def editar_servicio(id):
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.row_factory = sqlite3.Row
        servicio = conn.execute("SELECT * FROM servicios WHERE id=?", (id,)).fetchone()
        if request.method == 'POST':
            nombre = request.form['nombre']
            descripcion = request.form['descripcion']
            precio = request.form['precio']
            conn.execute("UPDATE servicios SET nombre=?, descripcion=?, precio=? WHERE id=?",
                        (nombre, descripcion, precio, id))
            flash('Servicio actualizado correctamente','success')
            return redirect(url_for('servicios'))
    return render_template('form_servicio.html', servicio=servicio)

# ---------------- RESERVAS ----------------
@app.route("/reservas")
def reservas():
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.row_factory = sqlite3.Row
        reservas = conn.execute("""
            SELECT r.id,
                u.nombre as usuario,
                s.nombre as servicio,
                r.fecha,
                r.hora
            FROM reservas r
            JOIN usuarios u ON r.id_usuario = u.id
            JOIN servicios s ON r.id_servicio = s.id
        """).fetchall()
    return render_template('reservas.html', reservas=reservas)

@app.route("/reserva/nueva", methods=['GET','POST'])
def nueva_reserva():
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.row_factory = sqlite3.Row
        usuarios = conn.execute("SELECT id, nombre FROM usuarios").fetchall()
        servicios = conn.execute("SELECT id, nombre FROM servicios").fetchall()
        if request.method == 'POST':
            id_usuario = request.form['id_usuario']
            id_servicio = request.form['id_servicio']
            fecha = request.form['fecha']
            hora = request.form['hora']
            conn.execute("INSERT INTO reservas(id_usuario,id_servicio,fecha,hora) VALUES(?,?,?,?)",
                        (id_usuario, id_servicio, fecha, hora))
            flash("Reserva realizada correctamente","success")
            return redirect(url_for("reservas"))
    return render_template('form_reserva.html', usuarios=usuarios, servicios=servicios)

@app.route("/reserva/eliminar/<int:id>")
def eliminar_reserva(id):
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.execute("DELETE FROM reservas WHERE id=?", (id,))
    flash("Reserva cancelada","success")
    return redirect(url_for("reservas"))

@app.route("/reserva/editar/<int:id>", methods=['GET','POST'])
def editar_reserva(id):
    if "usuario" not in session:
        return redirect(url_for("login"))
    with sqlite3.connect("reservas.db") as conn:
        conn.row_factory = sqlite3.Row
        reserva = conn.execute("SELECT * FROM reservas WHERE id=?", (id,)).fetchone()
        usuarios = conn.execute("SELECT id, nombre FROM usuarios").fetchall()
        servicios = conn.execute("SELECT id, nombre FROM servicios").fetchall()
        if request.method == 'POST':
            fecha = request.form['fecha']
            hora = request.form['hora']
            id_usuario = request.form['id_usuario']
            id_servicio = request.form['id_servicio']
            conn.execute("UPDATE reservas SET fecha=?, hora=?, id_usuario=?, id_servicio=? WHERE id=?",
                        (fecha, hora, id_usuario, id_servicio, id))
            flash('Reserva actualizada correctamente', 'success')
            return redirect(url_for('reservas'))
    return render_template('form_reserva.html', reserva=reserva, usuarios=usuarios, servicios=servicios)

if __name__ == "__main__":
    app.run(debug=True)
