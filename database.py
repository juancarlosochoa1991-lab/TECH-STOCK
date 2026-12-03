
import os
import mysql.connector


def obtener_conexion():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "tech_stock_db")
    )


def probar_conexion():
    conexion = None
    cursor = None

    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        print("Conexion exitosa a TECH STOCK")

        cursor.execute("SELECT COUNT(*) FROM equipos")
        total = cursor.fetchone()[0]

        print("Total de equipos registrados:", total)

    except mysql.connector.Error as error:
        print("Error de conexion:", error)

    finally:
        if cursor is not None:
            cursor.close()

        if conexion is not None:
            conexion.close()


if __name__ == "__main__":
    probar_conexion()
