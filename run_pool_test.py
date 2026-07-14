import psycopg2
from psycopg2 import pool

DB_CONFIG = {
    "database": "db_prueba1",
    "user": "postgres",
    "password": "root",
    "host": "localhost",
    "port": 5432
}

try:
    pool_conexiones = psycopg2.pool.SimpleConnectionPool(1, 5, **DB_CONFIG)
    print("Pool de conexiones creado con éxito.\n")

    conn = pool_conexiones.getconn()
    cursor = conn.cursor()

    cursor.execute("SELECT count(*) FROM estudiantes;")
    print("Registros en 'estudiantes':", cursor.fetchone()[0])

    cursor.close()
    pool_conexiones.putconn(conn)
    print("Conexión retornada al pool correctamente.")

    pool_conexiones.closeall()
    print("Pool cerrado.")

except Exception as e:
    print("Error al usar el pool:", e)
