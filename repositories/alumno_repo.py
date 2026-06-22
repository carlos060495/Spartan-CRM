from database.database_manager import Alumno
from datetime import datetime, timedelta

def _fila_a_alumno(fila):
    return Alumno(fila["id"], fila["nombre"], fila["apellidos"], fila["telefono"], fila["email"], fila["fecha_alta"], fila["modalidad"], fila["frecuencia"], fila["forma_pago"], fila["cuota"], fila["activo"], fila["notas"])

def _clausula_estado(estado):
    estado_normalizado = (estado or "activos").strip().lower()
    if estado_normalizado == "inactivos":
        return " WHERE activo = 0"
    if estado_normalizado == "todos":
        return ""
    return " WHERE activo = 1"

def obtener_todos(conn, estado = "activos"):
    try:
        cursor = conn.cursor()
        clausula = _clausula_estado(estado)
        cursor.execute(f"SELECT * FROM alumnos{clausula} ORDER BY nombre, apellidos")
        filas = cursor.fetchall()
        return [_fila_a_alumno(f) for f in filas]
    except Exception as e:
        print(f"Error al obtener alumnos: {e}")
        return []
    
def obtener_por_id(conn, alumno_id):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM alumnos WHERE id = ?", (alumno_id,))
        fila = cursor.fetchone()
        return _fila_a_alumno(fila) if fila else None
    except Exception as e:
        print(f"Error al obtener alumno por ID: {e}")
        return None

def crear(conn, alumno):
    try:
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO alumnos (nombre, apellidos, telefono, email, fecha_alta, modalidad, frecuencia, forma_pago, cuota, activo, notas) 
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                       (alumno.nombre, alumno.apellidos, alumno.telefono, alumno.email, alumno.fecha_alta, alumno.modalidad, alumno.frecuencia, alumno.forma_pago, alumno.cuota, alumno.activo, alumno.notas))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Error al crear alumno: {e}")
        return None
    
def actualizar(conn, alumno):
    try:
        cursor = conn.cursor()
        cursor.execute('''UPDATE alumnos SET nombre = ?, apellidos = ?, telefono = ?, email = ?, fecha_alta = ?, modalidad = ?, frecuencia = ?, forma_pago = ?, cuota = ?, activo = ?, notas = ? 
                          WHERE id = ?''', 
                       (alumno.nombre, alumno.apellidos, alumno.telefono, alumno.email, alumno.fecha_alta, alumno.modalidad, alumno.frecuencia, alumno.forma_pago, alumno.cuota, alumno.activo, alumno.notas, alumno.id))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al actualizar alumno: {e}")
        return False

def dar_de_baja(conn, alumno_id):
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE alumnos SET activo = 0 WHERE id = ?", (alumno_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al dar de baja alumno: {e}")
        return False

def reactivar(conn, alumno_id):
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE alumnos SET activo = 1 WHERE id = ?", (alumno_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al reactivar alumno: {e}")
        return False
    
def buscar(conn, texto, estado = "activos"):
    try:
        cursor = conn.cursor()
        like_texto = f"%{texto}%"
        clausula = _clausula_estado(estado)
        if clausula:
            cursor.execute(
                f"SELECT * FROM alumnos{clausula} AND (nombre LIKE ? OR apellidos LIKE ?) ORDER BY nombre, apellidos",
                (like_texto, like_texto),
            )
        else:
            cursor.execute(
                "SELECT * FROM alumnos WHERE (nombre LIKE ? OR apellidos LIKE ?) ORDER BY nombre, apellidos",
                (like_texto, like_texto),
            )
        filas = cursor.fetchall()
        return [_fila_a_alumno(f) for f in filas]
    except Exception as e:
        print(f"Error al buscar alumnos: {e}")
        return []
    
def calcular_proximo_pago(fecha_alta):
    try:
        hoy = datetime.now().date()
        fecha_base = datetime.strptime(fecha_alta, "%Y-%m-%d").date()

        # Avanza en ciclos de 30 días hasta obtener la próxima fecha posterior a hoy
        proximo = fecha_base
        while proximo <= hoy:
            proximo += timedelta(days = 30)

        return proximo.strftime("%Y-%m-%d")
    except Exception as e:
        print(f"Error al calcular próximo pago: {e}")
        return None
    
def esta_en_mora(conn, alumno_id, fecha_alta):
    try:
        hoy = datetime.now().date()
        fecha_base = datetime.strptime(fecha_alta, "%Y-%m-%d").date()

        # Si aún no venció el primer ciclo, no está en mora
        if hoy < (fecha_base + timedelta(days = 30)):
            return False

        # Inicio del ciclo actual (último vencimiento <= hoy)
        ciclo_inicio = fecha_base
        while (ciclo_inicio + timedelta(days = 30)) <= hoy:
            ciclo_inicio += timedelta(days = 30)

        ciclo_fin = ciclo_inicio + timedelta(days = 30)

        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT COUNT(*) AS total
            FROM pagos
            WHERE alumno_id = ?
              AND fecha >= ?
              AND fecha < ?
            """,
            (alumno_id, ciclo_inicio.strftime("%Y-%m-%d"), ciclo_fin.strftime("%Y-%m-%d"))
        )
        fila = cursor.fetchone()
        total_pagos = fila["total"] if fila else 0

        return total_pagos == 0
    except Exception as e:
        print(f"Error al verificar mora: {e}")
        return False
    
def obtener_en_mora(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM alumnos WHERE activo = 1")
        filas = cursor.fetchall()
        alumnos_mora = []
        for fila in filas:
            alumno = _fila_a_alumno(fila)
            if esta_en_mora(conn, alumno.id, alumno.fecha_alta):
                alumnos_mora.append(alumno)
        return alumnos_mora
    except Exception as e:
        print(f"Error al obtener alumnos en mora: {e}")
        return []