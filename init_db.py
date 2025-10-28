import sqlite3

conn = sqlite3.connect("reservas.db")
cursor = conn.cursor()

# TABLA USUARIOS
cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    contrasena TEXT NOT NULL,
    rol TEXT NOT NULL
)
""")

# TABLA SERVICIOS
cursor.execute("""
CREATE TABLE IF NOT EXISTS servicios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    precio REAL NOT NULL
)
""")

# TABLA RESERVAS
cursor.execute("""
CREATE TABLE IF NOT EXISTS reservas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL,
    id_servicio INTEGER NOT NULL,
    fecha TEXT NOT NULL,
    hora TEXT NOT NULL,
    FOREIGN KEY(id_usuario) REFERENCES usuarios(id),
    FOREIGN KEY(id_servicio) REFERENCES servicios(id)
)
""")

# INSERTAR DATOS SOLO SI NO EXISTEN
# INSERTA SI VACÍO
cursor.execute("SELECT COUNT(*) FROM usuarios")
if cursor.fetchone()[0] == 0:
    cursor.executemany("""
    INSERT INTO usuarios (nombre, email, contrasena, rol) VALUES (?,?,?,?)
    """, [
        ("Administrador", "admin@example.com", "1234", "admin"),
        ("Ana Torres", "ana@example.com", "1234", "cliente")
    ])

cursor.execute("SELECT COUNT(*) FROM servicios")
if cursor.fetchone()[0] == 0:
    cursor.executemany("""
    INSERT INTO servicios (nombre, descripcion, precio) VALUES (?,?,?)
    """, [
        ("Cancha de Futbol", "Cancha de césped sintético 7v7", 20.0),
        ("Sala de Reuniones", "Espacio con proyector y WiFi", 15.5),
        ("Cabina de Estudio", "Sala acústica individual", 10.0)
    ])

cursor.execute("SELECT COUNT(*) FROM reservas")
if cursor.fetchone()[0] == 0:
    cursor.execute("""
    INSERT INTO reservas (id_usuario, id_servicio, fecha, hora)
    VALUES (1, 1, '2025-10-27', '18:00')
    """)

conn.commit()
conn.close()

print("Base de datos creada y cargada con datos de ejemplo")
