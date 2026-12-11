
from flask import Flask, request, redirect, url_for, session, render_template_string
import sqlite3
from pathlib import Path
from functools import wraps

app = Flask(__name__)
app.secret_key = "huellitas_clave_academica"
DB = Path(__file__).with_name("huellitas.db")


class ConexionBD:

    def conectar(self):
        con = sqlite3.connect(DB)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        return con


conexion_bd = ConexionBD()


def conectar():
    return conexion_bd.conectar()
class Propietario:

    def __init__(self, nombre, documento, telefono, correo):
        self.nombre = nombre
        self.documento = documento
        self.telefono = telefono
        self.correo = correo

    def guardar(self, con):
        con.execute(
            """INSERT INTO propietarios
            (nombre, documento, telefono, correo)
            VALUES (?, ?, ?, ?)""",
            (self.nombre, self.documento, self.telefono, self.correo)
        )

class Mascota:

    def __init__(self, nombre, especie, raza, edad, propietario_id):
        self.nombre = nombre
        self.especie = especie
        self.raza = raza
        self.edad = edad
        self.propietario_id = propietario_id

    def guardar(self, con):
        con.execute(
           """INSERT INTO mascotas
           (nombre, especie, raza, edad, propietario_id)
            VALUES (?, ?, ?, ?, ?)""",
           (self.nombre, self.especie, self.raza,
            self.edad, self.propietario_id)
    )
class Servicio:

    def __init__(self, nombre, descripcion, valor):
        self.nombre = nombre
        self.descripcion = descripcion
        self.valor = valor

    def guardar(self, con):
        con.execute(
            """INSERT INTO servicios (nombre, descripcion, valor)
            VALUES (?, ?, ?)""",
            (self.nombre, self.descripcion, self.valor)
        )
        
class Cita:

    def __init__(self, propietario_id, mascota_id, servicio_id,
                 fecha, hora, estado="Pendiente"):
        self.propietario_id = propietario_id
        self.mascota_id = mascota_id
        self.servicio_id = servicio_id
        self.fecha = fecha
        self.hora = hora
        self.estado = estado

    def guardar(self, con):
        con.execute(
            """INSERT INTO citas
            (propietario_id, mascota_id, servicio_id, fecha, hora, estado)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (self.propietario_id, self.mascota_id,
             self.servicio_id, self.fecha, self.hora, self.estado)
        )
class AtencionVeterinaria:

    def __init__(self, mascota_id, fecha, motivo,
                 observaciones, veterinario):
        self.mascota_id = mascota_id
        self.fecha = fecha
        self.motivo = motivo
        self.observaciones = observaciones
        self.veterinario = veterinario

    def guardar(self, con):
        con.execute(
            """INSERT INTO atenciones
            (mascota_id, fecha, motivo, observaciones, veterinario)
            VALUES (?, ?, ?, ?, ?)""",
            (self.mascota_id, self.fecha, self.motivo,
             self.observaciones, self.veterinario)
        )
def preparar_bd():
    with conectar() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS propietarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            documento TEXT NOT NULL UNIQUE,
            telefono TEXT,
            correo TEXT
        );

        CREATE TABLE IF NOT EXISTS mascotas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            especie TEXT NOT NULL,
            raza TEXT,
            edad INTEGER,
            propietario_id INTEGER NOT NULL,
            FOREIGN KEY(propietario_id) REFERENCES propietarios(id)
        );

        CREATE TABLE IF NOT EXISTS servicios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            valor REAL
        );

        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            propietario_id INTEGER NOT NULL,
            mascota_id INTEGER NOT NULL,
            servicio_id INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            estado TEXT NOT NULL DEFAULT 'Pendiente',
            FOREIGN KEY(propietario_id) REFERENCES propietarios(id),
            FOREIGN KEY(mascota_id) REFERENCES mascotas(id),
            FOREIGN KEY(servicio_id) REFERENCES servicios(id)
        );

        CREATE TABLE IF NOT EXISTS atenciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mascota_id INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            motivo TEXT NOT NULL,
            observaciones TEXT,
            veterinario TEXT NOT NULL,
            FOREIGN KEY(mascota_id) REFERENCES mascotas(id)
        );
        """)

        # Datos de ejemplo para demostrar el prototipo.
        if con.execute("SELECT COUNT(*) FROM propietarios").fetchone()[0] == 0:
            con.execute(
                "INSERT INTO propietarios VALUES (1, ?, ?, ?, ?)",
                ("María López", "123456789", "3001234567", "maria@gmail.com")
            )
            con.execute(
                "INSERT INTO mascotas VALUES (1, ?, ?, ?, ?, 1)",
                ("Luna", "Perro", "Labrador", 3)
            )
            con.execute(
                "INSERT INTO servicios VALUES (1, ?, ?, ?)",
                ("Consulta general", "Revisión médica básica", 50000)
            )


def pagina(titulo, contenido):
    return render_template_string("""
    <!doctype html>
    <html lang="es">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>{{ titulo }} - Huellitas</title>
      <style>
        body {font-family: Arial; background:#F4F8F5; margin:0; color:#444}
        header {background:#397A59; color:white; padding:20px}
        main {max-width:1050px; margin:25px auto; background:white;
              padding:25px; border-radius:8px}
        a, button {background:#397A59; color:white; padding:9px 13px;
                   border:0; border-radius:5px; text-decoration:none;
                   display:inline-block; margin:4px; cursor:pointer}
        input, select, textarea {padding:9px; margin:5px;
                 border:1px solid #ccc; border-radius:4px}
        table {width:100%; border-collapse:collapse; margin-top:15px}
        th {background:#397A59; color:white}
        td, th {padding:10px; border:1px solid #ddd; text-align:left}
        .mensaje {background:#e8f4ec; padding:12px}
      </style>
    </head>
    <body>
      <header>
        <h1>HUELLITAS</h1>
        <p>Clínica Veterinaria</p>
      </header>
      <main>
        <h2>{{ titulo }}</h2>
        {{ contenido|safe }}
        <p><a href="{{ url_for('panel') }}">Inicio</a>
        <a href="{{ url_for('salir') }}">Cerrar sesión</a></p>
      </main>
    </body>
    </html>
    """, titulo=titulo, contenido=contenido)


def requiere_sesion(func):
    @wraps(func)
    def envoltura(*args, **kwargs):
        if "rol" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return envoltura


def permiso(*roles):
    def decorador(func):
        @wraps(func)
        def envoltura(*args, **kwargs):
            if session.get("rol") not in roles:
                return pagina("Acceso restringido",
                              "<p>No tienes permiso para consultar esta sección.</p>")
            return func(*args, **kwargs)
        return requiere_sesion(envoltura)
    return decorador


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        session["rol"] = request.form["rol"]
        session["owner_id"] = 1
        return redirect(url_for("panel"))

    contenido = """
    <form method="post">
      <p>Selecciona el tipo de usuario para ingresar al prototipo:</p>
      <select name="rol">
        <option value="administrador">Administrador</option>
        <option value="veterinario">Veterinario</option>
        <option value="propietario">Propietario</option>
      </select>
      <button type="submit">Iniciar sesión</button>
    </form>
    <p class="mensaje">Acceso académico de demostración.</p>
    """
    return pagina("Inicio de sesión", contenido)


@app.route("/salir")
def salir():
    session.clear()
    return redirect(url_for("login"))


@app.route("/panel")
@requiere_sesion
def panel():
    rol = session["rol"]
    enlaces = {
        "administrador": [
            ("Propietarios", "propietarios"),
            ("Mascotas", "mascotas"),
            ("Servicios", "servicios"),
            ("Citas", "citas"),
            ("Reportes", "reportes")
        ],
        "veterinario": [
            ("Citas", "citas"),
            ("Registro de atenciones", "atenciones"),
            ("Historial de mascotas", "historial")
        ],
        "propietario": [
            ("Mis mascotas", "mascotas"),
            ("Mis citas", "citas")
        ]
    }
    contenido = "<p>Bienvenido. Rol: <b>" + rol.title() + "</b></p>"
    for nombre, ruta in enlaces[rol]:
        contenido += f'<a href="/{ruta}">{nombre}</a>'
    return pagina("Panel principal", contenido)


def formulario_listado(titulo, campos, filas, encabezados):
    formulario = "<form method='post'>"
    for nombre, tipo, opciones in campos:
        formulario += f"<label>{nombre}</label><br>"
        if opciones:
            formulario += f"<select name='{tipo}' required>"
            for valor, texto in opciones:
                formulario += f"<option value='{valor}'>{texto}</option>"
            formulario += "</select><br>"
        else:
            entrada = "textarea" if tipo == "observaciones" else "input"
            if entrada == "textarea":
                formulario += f"<textarea name='{tipo}' placeholder='{nombre}'></textarea><br>"
            else:
                tipo_html = "number" if tipo in ("edad", "valor") else "text"
                formulario += f"<input name='{tipo}' type='{tipo_html}' placeholder='{nombre}' required><br>"
    formulario += "<button type='submit'>Guardar</button></form>"

    tabla = "<table><tr>"
    for h in encabezados:
        tabla += f"<th>{h}</th>"
    tabla += "</tr>"
    for fila in filas:
        tabla += "<tr>"
        for dato in fila:
            tabla += f"<td>{dato if dato is not None else ''}</td>"
        tabla += "</tr>"
    tabla += "</table>" if filas else "<p>No hay registros disponibles.</p>"
    return formulario + "<h3>Listado</h3>" + tabla


@app.route("/propietarios", methods=["GET", "POST"])
@permiso("administrador")
def propietarios():
    with conectar() as con:
        if request.method == "POST":
            try:
                propietario = Propietario(
                    request.form["nombre"],
                    request.form["documento"],
                    request.form["telefono"],
                    request.form["correo"]
                )
                propietario.guardar(con)

            except sqlite3.IntegrityError:
                return pagina(
                    "Propietarios",
                    "<p>El documento ya está registrado.</p>"
                )

        filas = con.execute(
            "SELECT nombre,documento,telefono,correo FROM propietarios"
        ).fetchall()

    campos = [
        ("Nombre completo", "nombre", None),
        ("Documento", "documento", None),
        ("Teléfono", "telefono", None),
        ("Correo electrónico", "correo", None)
    ]

    html = formulario_listado(
        "Propietarios",
        campos,
        filas,
        ["Nombre", "Documento", "Teléfono", "Correo"]
    )

    return pagina("Gestión de propietarios", html)

@app.route("/mascotas", methods=["GET", "POST"])
@permiso("administrador", "propietario")
def mascotas():
    with conectar() as con:
       if request.method == "POST" and session["rol"] == "administrador":
        mascota = Mascota(
        request.form["nombre"],
        request.form["especie"],
        request.form["raza"],
        request.form["edad"],
        request.form["propietario_id"]
    )

       mascota.guardar(con)

    if session["rol"] == "propietario":
            filas = con.execute("""
                SELECT m.nombre,m.especie,m.raza,m.edad,p.nombre
                FROM mascotas m JOIN propietarios p ON p.id=m.propietario_id
                WHERE m.propietario_id=?
            """, (session["owner_id"],)).fetchall()
            campos = []
    else:
            propietarios_lista = con.execute(
                "SELECT id,nombre FROM propietarios"
            ).fetchall()
            opciones = [(p["id"], p["nombre"]) for p in propietarios_lista]
            campos = [("Nombre de la mascota","nombre",None),
                      ("Especie","especie",[("Perro","Perro"),("Gato","Gato"),("Otra","Otra")]),
                      ("Raza","raza",None),("Edad","edad",None),
                      ("Propietario","propietario_id",opciones)]
            filas = con.execute("""
                SELECT m.nombre,m.especie,m.raza,m.edad,p.nombre
                FROM mascotas m JOIN propietarios p ON p.id=m.propietario_id
            """).fetchall()
    html = formulario_listado("Mascotas", campos, filas,
                              ["Nombre","Especie","Raza","Edad","Propietario"])
    return pagina("Gestión de mascotas", html)


@app.route("/servicios", methods=["GET", "POST"])
@permiso("administrador")
def servicios():
    with conectar() as con:
        if request.method == "POST":
            servicio = Servicio(
                request.form["nombre"],
                request.form["descripcion"],
                request.form["valor"]
            )
            servicio.guardar(con)

        filas = con.execute(
            "SELECT nombre,descripcion,valor FROM servicios"
        ).fetchall()

    campos = [
        ("Nombre del servicio", "nombre", None),
        ("Descripción", "descripcion", None),
        ("Valor informativo", "valor", None)
    ]


@app.route("/citas", methods=["GET", "POST"])
@permiso("administrador", "veterinario", "propietario")
def citas():
    with conectar() as con:
        if request.method == "POST" and session["rol"] != "propietario":
            mascota = con.execute(
                "SELECT propietario_id FROM mascotas WHERE id=?",
                (request.form["mascota_id"],)
            ).fetchone()

            if not mascota or mascota["propietario_id"] != int(request.form["propietario_id"]):
                return pagina("Citas", "<p>La mascota no corresponde al propietario seleccionado.</p>")

            cita = Cita(
                request.form["propietario_id"],
                request.form["mascota_id"],
                request.form["servicio_id"],
                request.form["fecha"],
                request.form["hora"],
                request.form["estado"]
            )
            cita.guardar(con)

        if session["rol"] == "propietario":
            filas = con.execute("""
                SELECT p.nombre,m.nombre,s.nombre,c.fecha,c.hora,c.estado
                FROM citas c JOIN propietarios p ON p.id=c.propietario_id
                JOIN mascotas m ON m.id=c.mascota_id
                JOIN servicios s ON s.id=c.servicio_id
                WHERE c.propietario_id=?
            """, (session["owner_id"],)).fetchall()
            campos = []
        else:
            propietarios_lista = con.execute(
                "SELECT id,nombre FROM propietarios"
            ).fetchall()
            mascotas_lista = con.execute(
                "SELECT id,nombre FROM mascotas"
            ).fetchall()
            servicios_lista = con.execute(
                "SELECT id,nombre FROM servicios"
            ).fetchall()

            campos = [
                ("Propietario", "propietario_id", [(x["id"], x["nombre"]) for x in propietarios_lista]),
                ("Mascota", "mascota_id", [(x["id"], x["nombre"]) for x in mascotas_lista]),
                ("Servicio", "servicio_id", [(x["id"], x["nombre"]) for x in servicios_lista]),
                ("Fecha (AAAA-MM-DD)", "fecha", None),
                ("Hora", "hora", None),
                ("Estado", "estado", [("Pendiente", "Pendiente"), ("Confirmada", "Confirmada"), ("Realizada", "Realizada")])
            ]

            filas = con.execute("""
                SELECT p.nombre,m.nombre,s.nombre,c.fecha,c.hora,c.estado
                FROM citas c JOIN propietarios p ON p.id=c.propietario_id
                JOIN mascotas m ON m.id=c.mascota_id
                JOIN servicios s ON s.id=c.servicio_id
            """).fetchall()

    html = formulario_listado(
        "Citas",
        campos,
        filas,
        ["Propietario", "Mascota", "Servicio", "Fecha", "Hora", "Estado"]
    )

    return pagina("Gestión de citas", html)


@app.route("/atenciones", methods=["GET", "POST"])
@permiso("veterinario")
def atenciones():
    with conectar() as con:
        if request.method == "POST":
            atencion = AtencionVeterinaria(
                request.form["mascota_id"],
                request.form["fecha"],
                request.form["motivo"],
                request.form["observaciones"],
                "Veterinario de turno"
            )
            atencion.guardar(con)

        mascotas_lista = con.execute(
            "SELECT id,nombre FROM mascotas"
        ).fetchall()

        filas = con.execute("""
            SELECT m.nombre,a.fecha,a.motivo,a.observaciones,a.veterinario
            FROM atenciones a JOIN mascotas m ON m.id=a.mascota_id
        """).fetchall()

    campos = [
        ("Mascota", "mascota_id", [(m["id"], m["nombre"]) for m in mascotas_lista]),
        ("Fecha (AAAA-MM-DD)", "fecha", None),
        ("Motivo de consulta", "motivo", None),
        ("Observaciones", "observaciones", None)
    ]

    html = formulario_listado(
        "Atenciones veterinarias",
        campos,
        filas,
        ["Mascota", "Fecha", "Motivo", "Observaciones", "Veterinario"]
    )

    return pagina("Registro de atenciones", html)


@app.route("/historial")
@permiso("veterinario")
def historial():
    with conectar() as con:
        filas = con.execute("""
            SELECT m.nombre,a.fecha,a.motivo,a.observaciones,a.veterinario
            FROM atenciones a JOIN mascotas m ON m.id=a.mascota_id
            ORDER BY a.fecha DESC
        """).fetchall()
    tabla = formulario_listado("Historial", [], filas,
                               ["Mascota","Fecha","Motivo","Observaciones","Veterinario"])
    return pagina("Historial de mascotas", tabla)


@app.route("/reportes")
@permiso("administrador")
def reportes():
    with conectar() as con:
        programadas = con.execute("SELECT COUNT(*) FROM citas").fetchone()[0]
        realizadas = con.execute(
            "SELECT COUNT(*) FROM citas WHERE estado='Realizada'"
        ).fetchone()[0]
        atenciones = con.execute("SELECT COUNT(*) FROM atenciones").fetchone()[0]
    html = f"""
    <p>Citas programadas: <b>{programadas}</b></p>
    <p>Citas realizadas: <b>{realizadas}</b></p>
    <p>Atenciones registradas: <b>{atenciones}</b></p>
    <p><i>Datos calculados a partir de los registros de demostración.</i></p>
    """
    return pagina("Reportes básicos", html)


if __name__ == "__main__":
    preparar_bd()
    app.run(debug=True)
    