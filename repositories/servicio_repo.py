from database.database_manager import Servicio

def _fila_a_servicio(fila):
    return Servicio(fila["id"], fila["modalidad"], fila["frecuencia"], fila["precio"], fila["descripcion"], fila["activo"])

def obtener_todos(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM servicios WHERE activo = 1 ORDER BY modalidad")
        filas = cursor.fetchall()
        return [_fila_a_servicio(fila) for fila in filas]
    except Exception as e:
        print(f"Error al obtener servicios: {e}")
        return []
    
def crear(conn, servicio):
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO servicios (modalidad, frecuencia, precio, descripcion, activo) VALUES (?, ?, ?, ?, ?)",
                       (servicio.modalidad, servicio.frecuencia, servicio.precio, servicio.descripcion, servicio.activo))
        conn.commit()
        return cursor.lastrowid
    except Exception as e:
        print(f"Error al crear servicio: {e}")
        return None
    
def actualizar(conn, servicio):
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE servicios SET modalidad = ?, frecuencia = ?, precio = ?, descripcion = ?, activo = ? WHERE id = ?",
                       (servicio.modalidad, servicio.frecuencia, servicio.precio, servicio.descripcion, servicio.activo, servicio.id))
        conn.commit()
        if cursor.rowcount > 0:
            return True
        else:            
            print(f"No se encontró el servicio con id {servicio.id} para actualizar.")
            return False
    except Exception as e:
        print(f"Error al actualizar servicio: {e}")
        return False
    
def eliminar(conn, id):
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE servicios SET activo = 0 WHERE id = ?", (id,))
        conn.commit()
        if cursor.rowcount > 0:
            return True
        else:
            print(f"No se encontró el servicio con id {id} para eliminar.")
            return False
    except Exception as e:
        print(f"Error al eliminar servicio: {e}")
        return False

def buscar_tarifa(conn, modalidad, frecuencia):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT precio FROM servicios WHERE modalidad = ? AND frecuencia = ? AND activo = 1", (modalidad, frecuencia))
        fila = cursor.fetchone()
        if fila:
            return fila["precio"]
        return None
    except Exception as e:
        print(f"Error al buscar tarifa: {e}")
        return None