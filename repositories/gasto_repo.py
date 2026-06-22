from database.database_manager import Gasto

def _fila_a_gasto(fila):
    return Gasto(fila["id"], fila["fecha"], fila["categoria"], fila["descripcion"], fila["importe"])

def obtener_todos(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM gastos ORDER BY fecha DESC")
        filas = cursor.fetchall()
        return [_fila_a_gasto(fila) for fila in filas]
    except Exception as e:
        print(f"Error al obtener gastos: {e}")
        return []
    
def obtener_por_mes(conn, mes):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM gastos WHERE substr(fecha, 1, 7) = ? ORDER BY fecha DESC", (mes,))
        filas = cursor.fetchall()
        return [_fila_a_gasto(fila) for fila in filas]
    except Exception as e:
        print(f"Error al obtener gastos por mes: {e}")
        return []
    
def crear(conn,gasto):
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO gastos (fecha, categoria, descripcion, importe) VALUES (?, ?, ?, ?)",
                       (gasto.fecha, gasto.categoria, gasto.descripcion, gasto.importe))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Error al crear gasto: {e}")
        return None
    
def actualizar(conn, gasto):
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE gastos SET fecha = ?, categoria = ?, descripcion = ?, importe = ? WHERE id = ?",
                       (gasto.fecha, gasto.categoria, gasto.descripcion, gasto.importe, gasto.id))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al actualizar gasto: {e}")
        return False
    
def eliminar(conn, gasto_id):
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM gastos WHERE id = ?", (gasto_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al eliminar gasto: {e}")
        return False
    
def total_mes(conn, mes):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(importe) FROM gastos WHERE substr(fecha, 1, 7) = ?", (mes,))
        suma = cursor.fetchone()   
        return suma[0] if suma[0] is not None else 0.0
    except Exception as e:
        print(f"Error al calcular total del mes: {e}")
        return 0.0