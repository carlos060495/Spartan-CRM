from datetime import date
from database.database_manager import Producto

def _fila_a_producto(fila):
    return Producto(fila["id"], fila["nombre"], fila["precio"], fila["stock"], fila["categoria"], fila["activo"])

def obtener_todos(conn):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM productos WHERE activo = 1 ORDER BY nombre")
        filas = cursor.fetchall()
        return [_fila_a_producto(fila) for fila in filas]
    except Exception as e:
        print(f"Error al obtener productos: {e}")
        return []
    
def crear(conn, producto):
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO productos (nombre, precio, stock, categoria, activo) VALUES (?, ?, ?, ?, ?)",
                       (producto.nombre, producto.precio, producto.stock, producto.categoria, producto.activo))
        producto_id = cursor.lastrowid

        # Alta de inventario: registrar costo como gasto para que impacte finanzas.
        importe_gasto = float(producto.precio) * int(producto.stock)
        if importe_gasto > 0:
            descripcion = f"Alta de producto: {producto.nombre} (stock inicial: {producto.stock})"
            cursor.execute(
                "INSERT INTO gastos (fecha, categoria, descripcion, importe) VALUES (?, ?, ?, ?)",
                (date.today().isoformat(), "Material", descripcion, importe_gasto),
            )

        conn.commit()
        return producto_id
    except Exception as e:
        conn.rollback()
        print(f"Error al crear producto: {e}")
        return None
    
def actualizar(conn, producto):
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE productos SET nombre = ?, precio = ?, stock = ?, categoria = ?, activo = ? WHERE id = ?",
                       (producto.nombre, producto.precio, producto.stock, producto.categoria, producto.activo, producto.id))
        conn.commit()
        if cursor.rowcount > 0:
            return True
        else:            
            print(f"No se encontró el producto con id {producto.id} para actualizar.")
            return False
    except Exception as e:
        print(f"Error al actualizar producto: {e}")
        return False
    
def eliminar(conn, id):
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE productos SET activo = 0 WHERE id = ?", (id,))
        conn.commit()
        if cursor.rowcount > 0:
            return True
        else:
            print(f"No se encontró el producto con id {id} para eliminar.")
            return False
    except Exception as e:
        print(f"Error al eliminar producto: {e}")
        return False
    
def registrar_venta(conn, prod_id, cantidad, fecha):
    if cantidad <= 0:
        return False
    try:        
        cursor = conn.cursor()
        # Verificar stock disponible
        cursor.execute("SELECT stock, precio FROM productos WHERE id = ? AND activo = 1", (prod_id,))
        fila = cursor.fetchone()
        if fila is None:
            return False
        stock_actual = fila["stock"]
        precio_actual = fila["precio"]
        if stock_actual < cantidad:
            return False
        
        importe_total = precio_actual * cantidad
        nuevo_stock = stock_actual - cantidad
        
        # Actualizar stock en la tabla de productos
        cursor.execute("UPDATE productos SET stock = ? WHERE id = ?", (nuevo_stock, prod_id))

        # Registrar la venta
        cursor.execute("INSERT INTO ventas_productos (producto_id, fecha, cantidad, importe_total) VALUES (?, ?, ?, ?)", (prod_id, fecha, cantidad, importe_total))
        
        
        conn.commit()
        return True
    except Exception as e:
        conn.rollback()
        print(f"Error al registrar venta: {e}")
        return False
    
def total_ventas_mes(conn, mes):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(importe_total) AS total FROM ventas_productos WHERE substr(fecha, 1, 7) = ?", (mes,))
        fila = cursor.fetchone()
        return fila["total"] if fila["total"] is not None else 0.0
    except Exception as e:
        print(f"Error al calcular total de ventas del mes: {e}")
        return 0.0