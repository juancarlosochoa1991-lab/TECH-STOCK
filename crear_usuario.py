
from database import obtener_conexion
from werkzeug.security import generate_password_hash
from getpass import getpass

conexion = obtener_conexion()
cursor = conexion.cursor()

try:
    nombre = "Administrador TECH STOCK"
    usuario = "admin"
    clave = getpass("Ingrese la clave del administrador: ")

    if len(clave) < 8:
        print("La clave debe tener al menos 8 caracteres.")
    else:
        clave_hash = generate_password_hash(clave)

        cursor.execute(
            "SELECT id_usuario FROM usuarios WHERE usuario = %s",
            (usuario,)
        )

        if cursor.fetchone():
            print("El usuario administrador ya existe.")
        else:
            sql = """
                INSERT INTO usuarios
                (nombre, usuario, clave, rol, estado)
                VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(sql, (
                nombre,
                usuario,
                clave_hash,
                "administrador",
                1
            ))

            conexion.commit()

            print("Usuario creado correctamente.")
            print("Usuario: admin")
            print("Rol: administrador")

except Exception as error:
    conexion.rollback()
    print("Error:", error)

finally:
    cursor.close()
    conexion.close()
