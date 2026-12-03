import os
import secrets
import subprocess
import json
import shutil
from pathlib import Path

from decimal import Decimal, InvalidOperation
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    abort
)

from werkzeug.security import check_password_hash, generate_password_hash
from database import obtener_conexion


# ==========================================
# CONFIGURACIÓN DE FLASK
# ==========================================

app = Flask(__name__)

app.secret_key = (
    os.environ.get("SECRET_KEY")
    or secrets.token_hex(32)
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ==========================================
# SEGURIDAD CSRF
# ==========================================

def token_csrf():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(32)

    return session["csrf_token"]


app.jinja_env.globals["token_csrf"] = token_csrf


def verificar_csrf():

    token = session.get("csrf_token", "")
    recibido = request.form.get("csrf_token", "")

    if not token or not secrets.compare_digest(token, recibido):
        abort(400)


# ==========================================
# CONTROL DE ACCESO
# ==========================================

def requiere_login(funcion):

    @wraps(funcion)
    def decorador(*args, **kwargs):

        if "id_usuario" not in session:
            return redirect(url_for("login"))

        return funcion(*args, **kwargs)

    return decorador


def requiere_admin(funcion):

    @wraps(funcion)
    def decorador(*args, **kwargs):

        if "id_usuario" not in session:
            return redirect(url_for("login"))

        if session.get("rol") != "administrador":
            abort(403)

        return funcion(*args, **kwargs)

    return decorador


# ==========================================
# INICIO DE SESIÓN
# ==========================================

@app.route("/", methods=["GET", "POST"])
def login():

    if "id_usuario" in session:
        return redirect(url_for("dashboard"))

    error = None

    if request.method == "POST":

        usuario = request.form.get("usuario", "").strip()
        clave = request.form.get("clave", "")

        if not usuario or not clave:

            return render_template(
                "login.html",
                error="Complete todos los campos."
            )

        conexion = None
        cursor = None

        try:

            conexion = obtener_conexion()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute("""
                SELECT *
                FROM usuarios
                WHERE usuario = %s
                AND estado = 1
            """, (usuario,))

            datos = cursor.fetchone()

            if datos and check_password_hash(
                datos["clave"], clave
            ):

                session.clear()

                session["id_usuario"] = datos["id_usuario"]
                session["nombre"] = datos["nombre"]
                session["usuario"] = datos["usuario"]
                session["rol"] = datos["rol"]

                token_csrf()

                return redirect(url_for("dashboard"))

            error = "Usuario o contraseña incorrectos."

        except Exception as e:

            print("Error de inicio de sesión:", e)

            error = "No se pudo conectar con el sistema."

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    return render_template(
        "login.html",
        error=error
    )


# ==========================================
# PANEL ADMINISTRATIVO
# ==========================================

@app.route("/dashboard")
@requiere_login
def dashboard():

    indicadores = {
        "equipos": None,
        "categorias": None,
        "movimientos": None,
        "usuarios": None
    }

    error = None
    conexion = None
    cursor = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute(
            "SELECT COUNT(*) AS total FROM equipos"
        )

        indicadores["equipos"] = cursor.fetchone()["total"]

        cursor.execute(
            "SELECT COUNT(*) AS total FROM categorias"
        )

        indicadores["categorias"] = cursor.fetchone()["total"]

        cursor.execute(
            "SELECT COUNT(*) AS total FROM movimientos"
        )

        indicadores["movimientos"] = cursor.fetchone()["total"]

        cursor.execute(
            "SELECT COUNT(*) AS total FROM usuarios"
        )

        indicadores["usuarios"] = cursor.fetchone()["total"]

    except Exception as e:

        print("Error del dashboard:", e)

        error = "No se pudieron cargar los indicadores."

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    return render_template(
        "dashboard.html",
        nombre=session["nombre"],
        rol=session["rol"],
        indicadores=indicadores,
        error=error
    )


# ==========================================
# LISTADO DE EQUIPOS
# ==========================================

@app.route("/equipos")
@requiere_login
def equipos():

    busqueda = request.args.get("buscar", "").strip()

    lista_equipos = []
    conexion = None
    cursor = None
    error = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        filtro = f"%{busqueda}%"

        cursor.execute("""
            SELECT
                e.id_equipo,
                e.codigo,
                e.nombre,
                e.marca,
                e.modelo,
                e.id_categoria,
                c.nombre AS categoria,
                e.precio,
                e.stock,
                e.stock_minimo,
                e.fecha_registro,
                e.estado
            FROM equipos e
            INNER JOIN categorias c
                ON e.id_categoria = c.id_categoria
            WHERE e.codigo LIKE %s
               OR e.nombre LIKE %s
               OR e.marca LIKE %s
            ORDER BY e.id_equipo DESC
        """, (filtro, filtro, filtro))

        lista_equipos = cursor.fetchall()

    except Exception as e:

        print("Error al consultar equipos:", e)

        error = "No se pudieron cargar los equipos."

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    return render_template(
        "equipos.html",
        equipos=lista_equipos,
        busqueda=busqueda,
        nombre=session["nombre"],
        rol=session["rol"],
        error=error
    )


# ==========================================
# OBTENER CATEGORÍAS
# ==========================================

def obtener_categorias():

    conexion = None
    cursor = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_categoria, nombre
            FROM categorias
            ORDER BY nombre
        """)

        return cursor.fetchall()

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()


# ==========================================
# VALIDAR DATOS DEL EQUIPO
# ==========================================

def validar_equipo(datos):

    codigo = datos.get("codigo", "").strip()
    nombre = datos.get("nombre", "").strip()
    marca = datos.get("marca", "").strip()
    modelo = datos.get("modelo", "").strip()

    if not codigo or not nombre or not marca:

        raise ValueError(
            "Complete los campos obligatorios."
        )

    if (
        len(codigo) > 30
        or len(nombre) > 150
        or len(marca) > 100
        or len(modelo) > 100
    ):

        raise ValueError(
            "Uno de los campos supera la longitud permitida."
        )

    try:

        id_categoria = int(datos.get("id_categoria", ""))

        precio = Decimal(datos.get("precio", ""))

        stock = int(datos.get("stock", ""))

        stock_minimo = int(datos.get("stock_minimo", ""))

    except (ValueError, TypeError, InvalidOperation):

        raise ValueError(
            "Ingrese valores numéricos válidos."
        )

    if id_categoria <= 0:

        raise ValueError(
            "Seleccione una categoría válida."
        )

    if not precio.is_finite():

        raise ValueError("Ingrese un precio válido.")

    if precio < 0 or stock < 0 or stock_minimo < 0:

        raise ValueError(
            "Los valores no pueden ser negativos."
        )

    if precio > Decimal("99999999.99"):

        raise ValueError("El precio supera el límite permitido.")

    if stock > 2147483647 or stock_minimo > 2147483647:

        raise ValueError("El stock supera el límite permitido.")

    return (
        codigo,
        nombre,
        marca,
        modelo,
        id_categoria,
        precio,
        stock,
        stock_minimo
    )


# ==========================================
# REGISTRAR NUEVO EQUIPO
# ==========================================

@app.route("/equipos/nuevo", methods=["GET", "POST"])
@requiere_login
def nuevo_equipo():

    equipo = {
        "stock": 0,
        "stock_minimo": 5
    }

    error = None
    conexion = None
    cursor = None

    if request.method == "POST":

        verificar_csrf()

        equipo = request.form.to_dict()

        try:

            datos = validar_equipo(equipo)

            conexion = obtener_conexion()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute("""
                SELECT id_equipo
                FROM equipos
                WHERE codigo = %s
            """, (datos[0],))

            if cursor.fetchone():

                raise ValueError(
                    "El código del equipo ya existe."
                )

            cursor.execute("""
                INSERT INTO equipos (
                    codigo,
                    nombre,
                    marca,
                    modelo,
                    id_categoria,
                    precio,
                    stock,
                    stock_minimo,
                    estado
                )
                VALUES (
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, 1
                )
            """, datos)

            conexion.commit()

            flash(
                "Equipo registrado correctamente.",
                "success"
            )

            return redirect(url_for("equipos"))

        except ValueError as e:

            error = str(e)

        except Exception as e:

            print("Error al registrar equipo:", e)

            if conexion is not None:
                conexion.rollback()

            error = "No se pudo registrar el equipo."

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    try:

        lista_categorias = obtener_categorias()

    except Exception as e:

        print("Error al cargar categorías:", e)

        lista_categorias = []

        error = error or "No se pudieron cargar las categorías."

    return render_template(
        "equipo_form.html",
        titulo="Registrar nuevo equipo",
        equipo=equipo,
        categorias=lista_categorias,
        nombre=session["nombre"],
        rol=session["rol"],
        modo="nuevo",
        error=error
    )


# ==========================================
# EDITAR EQUIPO
# ==========================================

@app.route(
    "/equipos/editar/<int:id_equipo>",
    methods=["GET", "POST"]
)
@requiere_login
def editar_equipo(id_equipo):

    if request.method == "POST":
        verificar_csrf()

    equipo = {}
    error = None
    conexion = None
    cursor = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM equipos
            WHERE id_equipo = %s
        """, (id_equipo,))

        equipo = cursor.fetchone()

        if not equipo:

            flash("El equipo no existe.", "error")

            return redirect(url_for("equipos"))

        if request.method == "POST":

            equipo.update(request.form.to_dict())

            equipo["id_equipo"] = id_equipo

            datos = validar_equipo(equipo)

            cursor.execute("""
                SELECT id_equipo
                FROM equipos
                WHERE codigo = %s
                AND id_equipo <> %s
            """, (datos[0], id_equipo))

            if cursor.fetchone():

                raise ValueError(
                    "El código ya está registrado."
                )

            cursor.execute("""
                UPDATE equipos
                SET codigo = %s,
                    nombre = %s,
                    marca = %s,
                    modelo = %s,
                    id_categoria = %s,
                    precio = %s,
                    stock = %s,
                    stock_minimo = %s
                WHERE id_equipo = %s
            """, datos + (id_equipo,))

            conexion.commit()

            flash(
                "Equipo actualizado correctamente.",
                "success"
            )

            return redirect(url_for("equipos"))

    except ValueError as e:

        error = str(e)

    except Exception as e:

        print("Error al editar equipo:", e)

        if conexion is not None:
            conexion.rollback()

        error = "No se pudo actualizar el equipo."

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    try:

        lista_categorias = obtener_categorias()

    except Exception as e:

        print("Error al cargar categorías:", e)

        lista_categorias = []

        error = error or "No se pudieron cargar las categorías."

    if not equipo:

        flash(error or "No se pudo cargar el equipo.", "error")

        return redirect(url_for("equipos"))

    return render_template(
        "equipo_form.html",
        titulo="Editar equipo",
        equipo=equipo,
        categorias=lista_categorias,
        nombre=session["nombre"],
        rol=session["rol"],
        modo="editar",
        error=error
    )


# ==========================================
# ACTIVAR Y DESACTIVAR EQUIPO
# ==========================================

@app.route(
    "/equipos/estado/<int:id_equipo>",
    methods=["POST"]
)
@requiere_login
def cambiar_estado_equipo(id_equipo):

    verificar_csrf()

    conexion = None
    cursor = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT estado
            FROM equipos
            WHERE id_equipo = %s
            FOR UPDATE
        """, (id_equipo,))

        equipo = cursor.fetchone()

        if not equipo:

            flash("El equipo no existe.", "error")

            return redirect(url_for("equipos"))

        nuevo_estado = 0 if equipo["estado"] == 1 else 1

        cursor.execute("""
            UPDATE equipos
            SET estado = %s
            WHERE id_equipo = %s
        """, (nuevo_estado, id_equipo))

        conexion.commit()

        flash(
            "Estado del equipo actualizado.",
            "success"
        )

    except Exception as e:

        print("Error al cambiar estado:", e)

        if conexion is not None:
            conexion.rollback()

        flash(
            "No se pudo actualizar el estado.",
            "error"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    return redirect(url_for("equipos"))


# ==========================================
# MÓDULO DE CATEGORÍAS
# ==========================================

@app.route("/categorias")
@requiere_login
def categorias():

    busqueda = request.args.get("buscar", "").strip()

    lista_categorias = []
    conexion = None
    cursor = None
    error = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        filtro = f"%{busqueda}%"

        cursor.execute("""
            SELECT
                c.id_categoria,
                c.nombre,
                c.descripcion,
                COUNT(e.id_equipo) AS total_equipos
            FROM categorias c
            LEFT JOIN equipos e
                ON c.id_categoria = e.id_categoria
            WHERE c.nombre LIKE %s
               OR c.descripcion LIKE %s
            GROUP BY
                c.id_categoria,
                c.nombre,
                c.descripcion
            ORDER BY c.nombre
        """, (filtro, filtro))

        lista_categorias = cursor.fetchall()

    except Exception as e:

        print("Error al consultar categorías:", e)

        error = "No se pudieron cargar las categorías."

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    return render_template(
        "categorias.html",
        categorias=lista_categorias,
        busqueda=busqueda,
        nombre=session["nombre"],
        rol=session["rol"],
        error=error
    )


# ==========================================
# VALIDAR CATEGORÍA
# ==========================================

def validar_categoria(datos):

    nombre = datos.get("nombre", "").strip()

    descripcion = datos.get("descripcion", "").strip()

    if not nombre:

        raise ValueError(
            "Ingrese el nombre de la categoría."
        )

    if len(nombre) > 100:

        raise ValueError(
            "El nombre supera los 100 caracteres."
        )

    if len(descripcion) > 255:

        raise ValueError(
            "La descripción supera los 255 caracteres."
        )

    return nombre, descripcion


# ==========================================
# REGISTRAR CATEGORÍA
# ==========================================

@app.route(
    "/categorias/nueva",
    methods=["GET", "POST"]
)
@requiere_admin
def nueva_categoria():

    categoria = {}
    error = None
    conexion = None
    cursor = None

    if request.method == "POST":

        verificar_csrf()

        categoria = request.form.to_dict()

        try:

            datos = validar_categoria(categoria)

            conexion = obtener_conexion()
            cursor = conexion.cursor(dictionary=True)

            cursor.execute("""
                SELECT id_categoria
                FROM categorias
                WHERE nombre = %s
            """, (datos[0],))

            if cursor.fetchone():

                raise ValueError(
                    "La categoría ya existe."
                )

            cursor.execute("""
                INSERT INTO categorias (
                    nombre,
                    descripcion
                )
                VALUES (%s, %s)
            """, datos)

            conexion.commit()

            flash(
                "Categoría registrada correctamente.",
                "success"
            )

            return redirect(url_for("categorias"))

        except ValueError as e:

            error = str(e)

        except Exception as e:

            print("Error al registrar categoría:", e)

            if conexion is not None:
                conexion.rollback()

            error = "No se pudo registrar la categoría."

        finally:

            if cursor is not None:
                cursor.close()

            if conexion is not None:
                conexion.close()

    return render_template(
        "categoria_form.html",
        titulo="Registrar nueva categoría",
        categoria=categoria,
        nombre=session["nombre"],
        rol=session["rol"],
        modo="nuevo",
        error=error
    )


# ==========================================
# EDITAR CATEGORÍA
# ==========================================

@app.route(
    "/categorias/editar/<int:id_categoria>",
    methods=["GET", "POST"]
)
@requiere_admin
def editar_categoria(id_categoria):

    if request.method == "POST":
        verificar_csrf()

    categoria = {}
    error = None
    conexion = None
    cursor = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM categorias
            WHERE id_categoria = %s
        """, (id_categoria,))

        categoria = cursor.fetchone()

        if not categoria:

            flash("La categoría no existe.", "error")

            return redirect(url_for("categorias"))

        if request.method == "POST":

            categoria.update(request.form.to_dict())

            categoria["id_categoria"] = id_categoria

            datos = validar_categoria(categoria)

            cursor.execute("""
                SELECT id_categoria
                FROM categorias
                WHERE nombre = %s
                AND id_categoria <> %s
            """, (datos[0], id_categoria))

            if cursor.fetchone():

                raise ValueError(
                    "El nombre ya está registrado."
                )

            cursor.execute("""
                UPDATE categorias
                SET nombre = %s,
                    descripcion = %s
                WHERE id_categoria = %s
            """, datos + (id_categoria,))

            conexion.commit()

            flash(
                "Categoría actualizada correctamente.",
                "success"
            )

            return redirect(url_for("categorias"))

    except ValueError as e:

        error = str(e)

    except Exception as e:

        print("Error al editar categoría:", e)

        if conexion is not None:
            conexion.rollback()

        error = "No se pudo actualizar la categoría."

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    if not categoria:

        flash(
            error or "No se pudo cargar la categoría.",
            "error"
        )

        return redirect(url_for("categorias"))

    return render_template(
        "categoria_form.html",
        titulo="Editar categoría",
        categoria=categoria,
        nombre=session["nombre"],
        rol=session["rol"],
        modo="editar",
        error=error
    )


# ==========================================
# ELIMINAR CATEGORÍA
# ==========================================

@app.route(
    "/categorias/eliminar/<int:id_categoria>",
    methods=["POST"]
)
@requiere_admin
def eliminar_categoria(id_categoria):

    verificar_csrf()

    conexion = None
    cursor = None

    try:

        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_categoria
            FROM categorias
            WHERE id_categoria = %s
            FOR UPDATE
        """, (id_categoria,))

        if not cursor.fetchone():

            flash("La categoría no existe.", "error")

            return redirect(url_for("categorias"))

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM equipos
            WHERE id_categoria = %s
        """, (id_categoria,))

        total = cursor.fetchone()["total"]

        if total > 0:

            flash(
                "No se puede eliminar una categoría "
                "que tiene equipos asociados.",
                "error"
            )

            return redirect(url_for("categorias"))

        cursor.execute("""
            DELETE FROM categorias
            WHERE id_categoria = %s
        """, (id_categoria,))

        conexion.commit()

        flash(
            "Categoría eliminada correctamente.",
            "success"
        )

    except Exception as e:

        print("Error al eliminar categoría:", e)

        if conexion is not None:
            conexion.rollback()

        flash(
            "No se pudo eliminar la categoría.",
            "error"
        )

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    return redirect(url_for("categorias"))


# ==========================================
# CERRAR SESIÓN
# ==========================================


# MÓDULO DE MOVIMIENTOS
@app.route('/movimientos')
@requiere_login
def movimientos():
    conexion = cursor = None
    registros = []
    error = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("""SELECT m.*, e.codigo, e.nombre AS equipo,
            u.nombre AS responsable FROM movimientos m
            JOIN equipos e ON e.id_equipo = m.id_equipo
            JOIN usuarios u ON u.id_usuario = m.id_usuario
            ORDER BY m.id_movimiento DESC""")
        registros = cursor.fetchall()
    except Exception as e:
        print('Error de movimientos:', e)
        error = 'No se pudieron cargar los movimientos.'
    finally:
        if cursor is not None: cursor.close()
        if conexion is not None: conexion.close()
    return render_template('movimientos.html', movimientos=registros,
        nombre=session['nombre'], rol=session['rol'], error=error)

@app.route('/movimientos/nuevo', methods=['GET', 'POST'])
@requiere_login
def nuevo_movimiento():
    conexion = cursor = None
    error = None
    equipos_activos = []
    datos = request.form.to_dict() if request.method == 'POST' else {}
    if request.method == 'POST':
        verificar_csrf()
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        if request.method == 'POST':
            try:
                id_equipo = int(datos.get('id_equipo', ''))
                cantidad = int(datos.get('cantidad', ''))
            except ValueError:
                raise ValueError('Seleccione un equipo y una cantidad entera válida.')
            tipo = datos.get('tipo')
            observacion = datos.get('observacion', '').strip()
            if tipo not in ('entrada', 'salida') or not 0 < cantidad <= 2147483647:
                raise ValueError('Seleccione un tipo y una cantidad positiva válida.')
            if len(observacion) > 255:
                raise ValueError('La observación supera los 255 caracteres.')
            if not conexion.in_transaction:
                conexion.start_transaction()
            cursor.execute('SELECT stock, estado FROM equipos WHERE id_equipo = %s FOR UPDATE', (id_equipo,))
            equipo = cursor.fetchone()
            if not equipo or equipo['estado'] != 1:
                raise ValueError('Seleccione un equipo activo.')
            stock = equipo['stock'] + (cantidad if tipo == 'entrada' else -cantidad)
            if stock < 0:
                raise ValueError('Stock insuficiente para realizar la salida.')
            if stock > 2147483647:
                raise ValueError('El stock supera el límite permitido.')
            cursor.execute('UPDATE equipos SET stock = %s WHERE id_equipo = %s', (stock, id_equipo))
            cursor.execute("""INSERT INTO movimientos (id_equipo, id_usuario, tipo, cantidad, observacion)
                VALUES (%s, %s, %s, %s, %s)""", (id_equipo, session['id_usuario'], tipo, cantidad, observacion))
            conexion.commit()
            flash('Movimiento registrado correctamente.', 'success')
            return redirect(url_for('movimientos'))
    except ValueError as e:
        if conexion is not None: conexion.rollback()
        error = str(e)
    except Exception as e:
        if conexion is not None: conexion.rollback()
        print('Error al registrar movimiento:', e)
        error = 'No se pudo registrar el movimiento.'
    finally:
        if cursor is not None: cursor.close()
        if conexion is not None: conexion.close()
    conexion = cursor = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute('SELECT id_equipo, codigo, nombre, stock FROM equipos WHERE estado = 1 ORDER BY nombre')
        equipos_activos = cursor.fetchall()
    except Exception as e:
        print(e)
        error = error or 'No se pudieron cargar los equipos.'
    finally:
        if cursor is not None: cursor.close()
        if conexion is not None: conexion.close()
    return render_template('movimiento_form.html', equipos=equipos_activos,
        datos=datos, nombre=session['nombre'], rol=session['rol'], error=error)

@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect(url_for("login"))


# ==========================================
# EJECUTAR EL SISTEMA
# ==========================================

# ==========================================
# MODULO DE REPORTES CON HASKELL
# ==========================================



@app.route("/reportes")
@requiere_login
def reportes():

    conexion = None
    cursor = None
    error = None
    lista_equipos = []
    resultado = None

    try:

        # Obtener datos reales de MySQL
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                codigo,
                nombre,
                marca,
                precio,
                stock,
                stock_minimo
            FROM equipos
            WHERE estado = 1
            ORDER BY nombre
        """)

        lista_equipos = cursor.fetchall()

        # Preparar datos para Haskell
        datos = "\n".join(
            f"{e['precio']} "
            f"{e['stock']} "
            f"{e['stock_minimo']}"
            for e in lista_equipos
        )

        # Ubicacion del programa Haskell
        ruta = (
            Path(__file__).resolve().parent
            / "haskell"
            / "reportes.hs"
        )

        # Ejecutar Haskell desde Python
        ejecutable = shutil.which("runghc") or r"C:\ghcup\bin\runghc.exe"
        proceso = subprocess.run(
            [
                ejecutable,
                str(ruta)
            ],
            input=datos,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=True
        )

        # Convertir respuesta JSON
        resultado = json.loads(proceso.stdout)

        print("Reporte generado mediante Haskell:")
        print(resultado)

    except Exception as e:

        print("Error al generar reportes:", e)

        error = (
            "No se pudo generar el reporte "
            "mediante Haskell."
        )

    finally:

        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()

    return render_template(
        "reportes.html",
        resultado=resultado,
        equipos=lista_equipos,
        nombre=session["nombre"],
        rol=session["rol"],
        error=error
    )

# ==========================================
# DIAGNÓSTICO LÓGICO CON PROLOG
# ==========================================
@app.route("/diagnostico")
@requiere_login
def diagnostico():
    conexion = cursor = None
    resultados = []
    error = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor(dictionary=True)
        cursor.execute("""SELECT codigo, nombre, stock, stock_minimo
            FROM equipos WHERE estado = 1 ORDER BY nombre""")
        equipos_activos = cursor.fetchall()
        datos = json.dumps(equipos_activos, ensure_ascii=False)
        ruta = Path(__file__).resolve().parent / "prolog" / "diagnostico.pl"
        ejecutable = shutil.which("swipl") or r"C:\Program Files\swipl\bin\swipl.exe"
        proceso = subprocess.run(
            [ejecutable, "-q", "-s", str(ruta), "-g", "main", "-t", "halt"],
            input=datos, capture_output=True, text=True,
            encoding="utf-8", timeout=30, check=True
        )
        resultados = json.loads(proceso.stdout)
        orden = {"critica": 0, "alta": 1, "normal": 2}
        resultados.sort(key=lambda e: orden[e["prioridad"]])
        print("Diagnóstico generado mediante Prolog:", resultados)
    except Exception as e:
        print("Error de diagnóstico:", e)
        error = "No se pudo generar el diagnóstico mediante Prolog. Revise la terminal."
        resultados = []
    finally:
        if cursor is not None: cursor.close()
        if conexion is not None: conexion.close()
    resumen = {p: sum(e["prioridad"] == p for e in resultados)
               for p in ("critica", "alta", "normal")}
    return render_template("diagnostico.html", resultados=resultados,
        resumen=resumen, error=error, nombre=session["nombre"], rol=session["rol"])



@app.before_request
def actualizar_sesion():
    if "id_usuario" not in session or request.endpoint in ("static", "logout"):
        return
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute("SELECT nombre, usuario, rol, estado FROM usuarios WHERE id_usuario=%s", (session["id_usuario"],))
        u = cursor.fetchone()
        if not u or u["estado"] != 1:
            session.clear()
            return redirect(url_for("login"))
        session.update(nombre=u["nombre"], usuario=u["usuario"], rol=u["rol"])
    finally:
        cursor.close()
        conexion.close()

@app.route("/usuarios")
@requiere_admin
def usuarios():
    buscar = request.args.get("buscar", "").strip()
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id_usuario,nombre,usuario,rol,estado FROM usuarios WHERE nombre LIKE %s OR usuario LIKE %s ORDER BY nombre", ("%"+buscar+"%", "%"+buscar+"%"))
        filas = cursor.fetchall()
    finally:
        cursor.close(); conexion.close()
    return render_template("usuarios.html", filas=filas, buscar=buscar)

@app.route("/usuarios/nuevo", methods=["GET","POST"])
@app.route("/usuarios/editar/<int:id_usuario>", methods=["GET","POST"])
@requiere_admin
def usuario_form(id_usuario=None):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    error = None
    try:
        datos = {"nombre":"", "usuario":"", "rol":"operador"}
        if id_usuario is not None:
            cursor.execute("SELECT id_usuario,nombre,usuario,rol,estado FROM usuarios WHERE id_usuario=%s", (id_usuario,))
            datos = cursor.fetchone()
            if not datos: abort(404)
        if request.method == "POST":
            verificar_csrf()
            datos.update({k:request.form.get(k, "").strip() for k in ("nombre","usuario","rol")})
            clave = request.form.get("clave", "")
            if not datos["nombre"] or len(datos["nombre"])>100 or not datos["usuario"] or len(datos["usuario"])>50 or datos["rol"] not in ("administrador","operador"):
                error = "Revise los campos obligatorios y el rol."
            elif (id_usuario is None or clave) and not 8 <= len(clave) <= 128:
                error = "La contraseña debe tener entre 8 y 128 caracteres."
            elif id_usuario == session["id_usuario"] and datos["rol"] != "administrador":
                error = "No puede cambiar su propio rol."
            else:
                cursor.execute("SELECT id_usuario FROM usuarios WHERE usuario=%s AND id_usuario<>%s", (datos["usuario"], id_usuario or 0))
                if cursor.fetchone(): error = "El nombre de usuario ya existe."
                else:
                    valores = (datos["nombre"],datos["usuario"],datos["rol"])
                    try:
                        if id_usuario is None:
                            cursor.execute("INSERT INTO usuarios(nombre,usuario,rol,clave,estado) VALUES(%s,%s,%s,%s,1)", valores+(generate_password_hash(clave),))
                        elif clave:
                            cursor.execute("UPDATE usuarios SET nombre=%s,usuario=%s,rol=%s,clave=%s WHERE id_usuario=%s", valores+(generate_password_hash(clave),id_usuario))
                        else:
                            cursor.execute("UPDATE usuarios SET nombre=%s,usuario=%s,rol=%s WHERE id_usuario=%s", valores+(id_usuario,))
                        conexion.commit()
                        return redirect(url_for("usuarios"))
                    except Exception:
                        conexion.rollback(); error = "No se pudo guardar el usuario."
        return render_template("usuario_form.html", datos=datos, id_usuario=id_usuario, error=error)
    finally:
        cursor.close(); conexion.close()

@app.post("/usuarios/estado/<int:id_usuario>")
@requiere_admin
def estado_usuario(id_usuario):
    verificar_csrf()
    if id_usuario == session["id_usuario"]: abort(403)
    conexion = obtener_conexion()
    cursor = conexion.cursor()
    try:
        cursor.execute("UPDATE usuarios SET estado=IF(estado=1,0,1) WHERE id_usuario=%s", (id_usuario,))
        conexion.commit()
    finally:
        cursor.close(); conexion.close()
    return redirect(url_for("usuarios"))


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )