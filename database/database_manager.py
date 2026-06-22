import sqlite3

class Alumno():
    def __init__(self, id, nombre, apellidos, telefono, email, fecha_alta, modalidad, frecuencia, forma_pago, cuota, activo, notas):
        self.id = id 
        self.nombre = nombre
        self.apellidos = apellidos 
        self.telefono = telefono 
        self.email = email
        self.fecha_alta = fecha_alta
        self.modalidad = modalidad 
        self.frecuencia = frecuencia 
        self.forma_pago = forma_pago 
        self.cuota = cuota 
        self.activo = activo
        self.notas = notas

    def __str__(self):
        return f"Alumno: {self.nombre} {self.apellidos} - {'Activo' if self.activo else 'Inactivo'}"

class Asistencia():
    def __init__(self, id, alumno_id, fecha, hora, nota):
        self.id = id 
        self.alumno_id = alumno_id
        self.fecha = fecha
        self.hora = hora 
        self.nota = nota

    def __str__(self):
        return f"Asistencia de {self.alumno_id} el {self.fecha} a las {self.hora} - Nota: {self.nota}"

class Gasto():
    def __init__(self, id, fecha, categoria, descripcion, importe):
        self.id = id 
        self.fecha = fecha
        self.categoria = categoria
        self.descripcion = descripcion
        self.importe = importe

    def __str__(self):
        return f"Gasto el {self.fecha} - {self.categoria}: {self.descripcion} - Importe: {self.importe}"

class Pago():
    def __init__(self, id, alumno_id, fecha, importe, mes, forma_pago, concepto):
        self.id = id 
        self.alumno_id = alumno_id 
        self.fecha = fecha
        self.importe = importe
        self.mes = mes 
        self.forma_pago = forma_pago 
        self.concepto = concepto

    def __str__(self):
        return f"Pago de {self.alumno_id} el {self.fecha} - Importe: {self.importe} - Mes: {self.mes} - Forma de pago: {self.forma_pago} - Concepto: {self.concepto}"

class Producto():
    def __init__(self, id, nombre, precio, stock, categoria, activo):
        self.id = id 
        self.nombre = nombre 
        self.precio = precio 
        self.stock = stock 
        self.categoria = categoria 
        self.activo = activo

    def __str__(self):
        return f"{self.nombre} - Precio: {self.precio} - Stock: {self.stock} - {'Activo' if self.activo else 'Inactivo'}"   
        
class Servicio():
    def __init__(self, id, modalidad, frecuencia, precio, descripcion, activo):
        self.id = id 
        self.modalidad = modalidad
        self.frecuencia = frecuencia
        self.precio = precio 
        self.descripcion = descripcion 
        self.activo = activo

    def __str__(self):
        return f"{self.modalidad} - Frecuencia: {self.frecuencia} - Precio: {self.precio} - {'Activo' if self.activo else 'Inactivo'}"

class VentaProducto():
    def __init__(self, id, producto_id, fecha, cantidad, importe_total):
        self.id = id 
        self.producto_id = producto_id 
        self.fecha = fecha
        self.cantidad = cantidad
        self.importe_total = importe_total

    def __str__(self):
        return f"Venta de producto {self.producto_id} el {self.fecha} - Cantidad: {self.cantidad} - Importe total: {self.importe_total}"