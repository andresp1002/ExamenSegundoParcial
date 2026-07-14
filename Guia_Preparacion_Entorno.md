# Guía de Preparación del Entorno de Examen
## Asignatura: Prácticas de Gestión de la Información

Esta guía le ayudará a configurar paso a paso las herramientas necesarias para la parte práctica del examen: instalación de **Jupyter Notebook**, instalación de **PostgreSQL**, y pruebas básicas de conectividad, transacciones y control transaccional parcial (`SAVEPOINT`).

---

## PASO 1: Instalación Local de Jupyter Notebook

Tiene tres opciones principales para contar con Jupyter Notebook en su equipo local con Windows:

### Opción A: A través de VS Code (Recomendado)
Si ya tiene instalado **Visual Studio Code**, no requiere instalar la aplicación Jupyter clásica por separado:
1. Abra **VS Code**.
2. Abra el panel de Extensiones (`Ctrl + Shift + X`).
3. Busque e instale la extensión oficial **Jupyter** (publicada por Microsoft).
4. Cree un nuevo archivo con extensión `.ipynb` (ej. `prueba.ipynb`) o abra el examen. VS Code le sugerirá automáticamente instalar el motor de ejecución de Python cuando intente ejecutar su primera celda.

### Opción B: Instalación con Miniconda o Anaconda
1. Descargue e instale [Miniconda](https://docs.anaconda.com/miniconda/) (una versión ligera de Anaconda).
2. Abra la terminal **Miniconda Prompt** desde el menú de inicio de Windows.
3. Ejecute el siguiente comando para instalar Jupyter:
   ```bash
   conda install -c conda-forge notebook
   ```
4. Para iniciar la aplicación, ejecute:
   ```bash
   jupyter notebook
   ```

### Opción C: Instalación tradicional con `pip`
Si ya cuenta con una instalación global o entorno virtual de Python, abra su consola (CMD o PowerShell) y ejecute:
```bash
pip install notebook
```
Para iniciar el servidor local, ejecute:
```bash
jupyter notebook
```

---

## PASO 2: Cómo Ejecutar el Código de Prueba en Jupyter

Una vez que tenga abierto Jupyter Notebook en su navegador o en VS Code:

1. **Cree un nuevo cuaderno (Notebook):**
   * En la esquina superior derecha, haga clic en **New** -> **Python 3** (en Jupyter clásico) o cree un archivo vacío de Jupyter en VS Code (`Ctrl + Shift + P` -> *Create: New Jupyter Notebook*).
2. **Copie y pegue los códigos de esta guía:**
   * A continuación, encontrará dos bloques de código en los **Pasos 4 y 5**.
   * Deberá copiar cada bloque de código y pegarlo en una celda de su nuevo cuaderno.
   * Ejecute las celdas una a una para verificar que su entorno local responde correctamente.

---

## PASO 3: Instalación de PostgreSQL

Siga con cuidado el proceso para configurar su motor de base de datos relacional:

1. **Descarga:**
   * Descargue el instalador oficial de Windows desde: [PostgreSQL Windows Installer](https://www.postgresql.org/download/windows/).
   * Seleccione la última versión estable (PostgreSQL 15, 16 o 17).
2. **Instalación:**
   * Ejecute el archivo instalador `.exe`.
   * Seleccione obligatoriamente: **PostgreSQL Server**, **pgAdmin 4** y **Command Line Tools**.
3. **Credenciales:**
   * Ingrese una contraseña de su elección para el usuario administrador predeterminado `postgres`. **Asegúrese de recordar esta contraseña.**
   * Conserve el puerto predeterminado: `5432`.
4. **Base de Datos de Prueba:**
   * Abra la aplicación de administración gráfica **pgAdmin 4**.
   * Expanda el servidor local e introduzca la contraseña de administración configurada.
   * Haga clic derecho sobre **Databases** -> **Create** -> **Database...**.
   * Asigne el nombre **`db_prueba`** y haga clic en **Save**.

---

## PASO 4: Prueba Básica de Conexión en Python

Copie y pegue el código de este paso en su nuevo cuaderno Jupyter para probar la conectividad simple.

### 4.1 Instalación del controlador en el Notebook
Cree una primera celda en su cuaderno con el siguiente comando para asegurarse de tener el driver necesario:
```python
# Instalar psycopg2-binary directamente
!pip install psycopg2-binary
```

### 4.2 Script de Conexión
Cree una segunda celda en su cuaderno, pegue el siguiente código, cambie `'tu_password'` por su contraseña real de PostgreSQL y ejecútelo:
```python
import psycopg2

try:
    # 1. Establecer conexión
    conexion = psycopg2.connect(
        database="db_prueba",
        user="postgres",
        password="tu_password",  # <-- Escriba su contraseña aquí
        host="localhost",
        port=5432
    )
    print("¡Conexión establecida con éxito!")
    
    # 2. Crear cursor y ejecutar consulta
    cursor = conexion.cursor()
    cursor.execute("SELECT version();")
    
    # 3. Mostrar versión del motor
    version_bd = cursor.fetchone()
    print(f"Versión de PostgreSQL detectada: {version_bd[0]}")
    
    # 4. Cerrar recursos
    cursor.close()
    conexion.close()
    print("Conexión cerrada correctamente.")
    
except Exception as e:
    print(f"Fallo al conectar a la base de datos: {e}")
```

---

## PASO 5: Prueba Avanzada: Pool de Conexiones y Transacciones con Savepoints

Para simular una lógica transaccional compleja pero simplificada, siga estos pasos:

1. Ingrese a **pgAdmin 4**, abra la herramienta de consultas (**Query Tool**) sobre su base de datos `db_prueba` y ejecute este script para crear la tabla de prueba:
   ```sql
   CREATE TABLE estudiantes (
       id INT PRIMARY KEY,
       nombre VARCHAR(100) UNIQUE NOT NULL
   );
   ```

2. Cree una nueva celda en su cuaderno Jupyter, pegue el siguiente script completo y ejecútelo. Este script insertará un estudiante exitosamente y forzará un error controlado en una segunda inserción (con ID duplicado), resolviéndolo mediante un `SAVEPOINT`:

```python
import psycopg2
from psycopg2 import pool

DB_CONFIG = {
    "database": "db_prueba",
    "user": "postgres",
    "password": "tu_password",  # <-- Escriba su contraseña aquí
    "host": "localhost",
    "port": 5432
}

try:
    # 1. Instanciar pool de conexiones
    pool_conexiones = psycopg2.pool.SimpleConnectionPool(1, 5, **DB_CONFIG)
    print("Pool de conexiones creado con éxito.\n")
    
    # 2. Obtener conexión limpia y cursor
    conn = pool_conexiones.getconn()
    cursor = conn.cursor()
    
    # Limpiar registros previos
    cursor.execute("TRUNCATE TABLE estudiantes;")
    conn.commit()
    
    # ================= INICIO DE LA TRANSACCIÓN =================
    cursor.execute("BEGIN;")
    print("Transacción principal iniciada...")
    
    # --- OPERACIÓN 1: Registrar al Estudiante A (Exitoso) ---
    cursor.execute("INSERT INTO estudiantes (id, nombre) VALUES (1, 'Ana Pérez');")
    print("-> Estudiante 1 (Ana) registrado correctamente.")
    
    # --- ESTABLECER SAVEPOINT ---
    cursor.execute("SAVEPOINT sp_estudiante_b;")
    print("-> SAVEPOINT 'sp_estudiante_b' creado.")
    
    try:
        # --- OPERACIÓN 2: Registrar al Estudiante B forzando un ID duplicado (Falla) ---
        cursor.execute("INSERT INTO estudiantes (id, nombre) VALUES (1, 'Carlos Gómez');")
        print("-> Estudiante 2 registrado.")
        cursor.execute("RELEASE SAVEPOINT sp_estudiante_b;")
        
    except Exception as e_interno:
        # En caso de error interno, revertimos únicamente la operación 2
        print(f"\n[!] Error detectado en la Operación 2: {e_interno}")
        cursor.execute("ROLLBACK TO SAVEPOINT sp_estudiante_b;")
        print("-> Rollback parcial aplicado al SAVEPOINT. Operación 1 queda a salvo.")
    
    # --- CONFIRMAR TRANSACCIÓN ---
    cursor.execute("COMMIT;")
    print("\nTransacción confirmada globalmente (COMMIT).")
    
    # 3. Comprobar registros guardados
    cursor.execute("SELECT * FROM estudiantes;")
    resultado = cursor.fetchall()
    print(f"\nRegistros en la tabla 'estudiantes': {resultado}")
    
    # 4. Devolver conexión al pool y liberar
    cursor.close()
    pool_conexiones.putconn(conn)
    print("\nConexión retornada al pool correctamente.")
    
    pool_conexiones.closeall()
    print("¡Éxitos! Estás listo para el examen.")
    
except Exception as e_global:
    print(f"Error general en el proceso: {e_global}")
```

---

## PASO 6: Verificación de Preparación Exitosa

Al ejecutar la última celda del **Paso 5**, debería observar la salida por consola confirmando que la conexión regresó al pool con éxito y mostrando el mensaje final en pantalla:

```text
¡Éxitos! Estás listo para el examen.
```

Si todo se ejecutó sin errores críticos generales, **¡Felicidades! 🎉 Has configurado tu entorno correctamente y cuentas con la base técnica para resolver el examen.**
