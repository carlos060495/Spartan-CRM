from database.database_manager import Pago

def _fila_a_pago(fila):
    return Pago(fila["id"], fila["alumno_id"], fila["fecha"], fila["importe"], fila["mes"], fila["forma_pago"], fila["concepto"]) 

def obtener_por_alumno(conn, alumno_id):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pagos WHERE alumno_id = ? ORDER BY fecha DESC", (alumno_id,))
        filas = cursor.fetchall()
        return [_fila_a_pago(f) for f in filas]
    except Exception as e:
        print(f"Error al obtener pagos por alumno: {e}")
        return []

def obtener_por_mes(conn, mes):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pagos WHERE mes = ? ORDER BY fecha DESC", (mes,))
        filas = cursor.fetchall()
        return [_fila_a_pago(f) for f in filas]
    except Exception as e:
        print(f"Error al obtener pagos por mes: {e}")
        return []
    
def crear(conn, pago):
    try:
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO pagos (alumno_id, fecha, importe, mes, forma_pago, concepto) 
                          VALUES (?, ?, ?, ?, ?, ?)''', 
                       (pago.alumno_id, pago.fecha, pago.importe, pago.mes, pago.forma_pago, pago.concepto))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Error al crear pago: {e}")
        return None
    
def actualizar(conn, pago):
    try:
        cursor = conn.cursor()
        cursor.execute('''UPDATE pagos SET alumno_id = ?, fecha = ?, importe = ?, mes = ?, forma_pago = ?, concepto = ? 
                          WHERE id = ?''', 
                       (pago.alumno_id, pago.fecha, pago.importe, pago.mes, pago.forma_pago, pago.concepto, pago.id))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al actualizar pago: {e}")
        return False
    
def eliminar(conn, pago_id):
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM pagos WHERE id = ?", (pago_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        print(f"Error al eliminar pago: {e}")
        return False
    
def total_mes(conn, mes):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(importe) as total FROM pagos WHERE mes = ?", (mes,))
        fila = cursor.fetchone()
        return fila["total"] if fila["total"] is not None else 0.0
    except Exception as e:
        print(f"Error al calcular total por mes: {e}")
        return 0.0