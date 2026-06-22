import sqlite3
import sys
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox



DB_FILENAME = "spartan_team.db"
TABLAS_REQUERIDAS = {
    "alumnos",
    "pagos",
    "gastos",
    "asistencias",
    "servicios",
    "productos",
    "ventas_productos",
}


def _obtener_directorio_base_app():
    # En modo .exe, la DB debe vivir junto al ejecutable (externa al binario).
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    # En desarrollo, usamos la raíz del proyecto.
    return Path(__file__).resolve().parent.parent


def obtener_ruta_db():
    base_dir = _obtener_directorio_base_app()
    ruta_preferida = base_dir / DB_FILENAME

    # Compatibilidad con versiones anteriores que guardaban la DB en /database.
    ruta_legacy = Path(__file__).resolve().parent / DB_FILENAME

    if ruta_preferida.exists():
        return ruta_preferida
    if not getattr(sys, "frozen", False) and ruta_legacy.exists():
        return ruta_legacy

    return ruta_preferida


def conectar_db(ruta_db = None):
    db_path = ruta_db or obtener_ruta_db()
    db_path.parent.mkdir(parents = True, exist_ok = True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def _obtener_tablas_existentes(ruta_db):
    if not ruta_db.exists():
        return set()

    try:
        conn = sqlite3.connect(ruta_db)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        tablas = {fila[0] for fila in cursor.fetchall()}
        conn.close()
        return tablas
    except Exception:
        return set()

def _elegir_base_datos_existente(ruta_sugerida):
    raiz = tk.Tk()
    raiz.withdraw()

    try:
        if ruta_sugerida.exists() and TABLAS_REQUERIDAS.issubset(_obtener_tablas_existentes(ruta_sugerida)):
            return ruta_sugerida

        usar_existente = messagebox.askyesno(
            "Base de datos",
            "No se encontró una base de datos válida. ¿Quieres localizar una existente antes de crear una nueva?",
        )
        if usar_existente:
            seleccion = filedialog.askopenfilename(
                title = "Seleccionar base de datos",
                filetypes = [("SQLite DB", "*.db"), ("Todos los archivos", "*.*")],
            )
            if seleccion:
                ruta_seleccionada = Path(seleccion)
                if ruta_seleccionada.exists():
                    return ruta_seleccionada

        return ruta_sugerida
    finally:
        raiz.destroy()

def crear_tablas(conn):
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.execute('''CREATE TABLE IF NOT EXISTS alumnos (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   nombre TEXT NOT NULL,
                   apellidos TEXT NOT NULL,
                   telefono TEXT,
                   email TEXT,
                   fecha_alta TEXT NOT NULL,
                   modalidad TEXT,
                   frecuencia TEXT,
                   forma_pago TEXT,
                   cuota REAL DEFAULT 0,
                   activo INTEGER DEFAULT 1,
                   notas TEXT)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS pagos (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   alumno_id INTEGER NOT NULL,
                   fecha TEXT NOT NULL,
                   importe REAL NOT NULL,
                   mes TEXT NOT NULL,
                   forma_pago TEXT,
                   concepto TEXT,
                   FOREIGN KEY(alumno_id) REFERENCES alumnos(id))''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS gastos (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   fecha TEXT NOT NULL,
                   categoria TEXT,
                   descripcion TEXT,
                   importe REAL NOT NULL)''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS asistencias (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   alumno_id INTEGER NOT NULL,
                   fecha TEXT NOT NULL,
                   hora TEXT,
                   nota TEXT,
                   FOREIGN KEY(alumno_id) REFERENCES alumnos(id))''')

    cursor.execute('''CREATE TABLE IF NOT EXISTS servicios (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   modalidad TEXT NOT NULL,
                   frecuencia TEXT NOT NULL,
                   precio REAL NOT NULL,
                   descripcion TEXT,
                   activo INTEGER DEFAULT 1)''')
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS productos(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   nombre TEXT NOT NULL,
                   precio REAL NOT NULL,
                   stock INTEGER DEFAULT 0,
                   categoria TEXT,
                   activo INTEGER DEFAULT 1)''')
      
    cursor.execute('''CREATE TABLE IF NOT EXISTS ventas_productos(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   producto_id INTEGER NOT NULL,
                   fecha TEXT NOT NULL,
                   cantidad INTEGER NOT NULL,
                   importe_total REAL NOT NULL,
                   FOREIGN KEY(producto_id) REFERENCES productos(id))''')
    
    conn.commit()

def inicializar_db():
    ruta_sugerida = obtener_ruta_db()
    ruta_db = _elegir_base_datos_existente(ruta_sugerida)
    conn = conectar_db(ruta_db)
    crear_tablas(conn)
    return conn