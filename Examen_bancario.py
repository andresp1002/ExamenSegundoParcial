import psycopg2
from psycopg2 import pool
import time
from datetime import datetime

# Configuración de conexión a PostgreSQL
DB_CONFIG = {
    "database": "db_prueba1",
    "user": "postgres",
    "password": "root",
    "host": "localhost",
    "port": 5432
}

# Inicialización de la variable de control del pool
db_pool = None

def inicializar_pool():
    """Inicializa el pool de conexiones con la configuración adecuada."""
    global db_pool

    if db_pool is None:
        try:
            db_pool = psycopg2.pool.SimpleConnectionPool(3, 10, **DB_CONFIG)
        except Exception as exc:
            raise RuntimeError(f"No se pudo inicializar el pool de conexiones: {exc}") from exc

    return db_pool


def obtener_conexion():
    """Obtiene una conexión activa del pool."""
    if db_pool is None:
        inicializar_pool()

    try:
        return db_pool.getconn(timeout=5)
    except psycopg2.pool.PoolError as exc:
        print(f"No hay conexiones disponibles en el pool: {exc}")
        return None


def liberar_conexion(conn):
    """Libera una conexión devolviéndola al pool."""
    if conn is None:
        return

    if db_pool is None:
        conn.close()
        return

    try:
        db_pool.putconn(conn)
    except psycopg2.pool.PoolError as exc:
        print(f"Error al devolver la conexión al pool: {exc}")
        try:
            conn.close()
        except Exception:
            pass