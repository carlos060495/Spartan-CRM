import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import date, datetime
from database.database_manager import Producto
from repositories import producto_repo


class ProductosTab(ctk.CTkFrame):
    def __init__(self, parent, conn, on_data_changed = None):
        super().__init__(parent, fg_color = "#1A1D23")
        self.parent = parent
        self.conn = conn
        self.on_data_changed = on_data_changed
        self._crear_ui()

    def _crear_ui(self):
        self.grid_rowconfigure(1, weight = 1)
        self.grid_columnconfigure(0, weight = 1)

        self.franja_superior = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.franja_superior.grid(row = 0, column = 0, sticky = "ew", padx = 24, pady = (24, 16))
        self.franja_superior.grid_columnconfigure(0, weight = 1)

        titulo = ctk.CTkLabel(
            self.franja_superior,
            text = "Productos",
            font = ctk.CTkFont(size = 30, weight = "bold"),
            text_color = "#E4E7EB",
        )
        titulo.grid(row = 0, column = 0, sticky = "w")

        self.boton_agregar_producto = ctk.CTkButton(
            self.franja_superior,
            text = "+ Anadir producto",
            fg_color = "#EF4444",
            hover_color = "#C0392B",
            text_color = "#FFFFFF",
            corner_radius = 8,
            width = 160,
            command = self._al_hacer_click_agregar,
        )
        self.boton_agregar_producto.grid(row = 0, column = 1, sticky = "e")

        self.boton_registrar_venta = ctk.CTkButton(
            self.franja_superior,
            text = "Registrar venta",
            fg_color = "#0EA5A4",
            hover_color = "#0F766E",
            text_color = "#FFFFFF",
            corner_radius = 8,
            width = 150,
            command = self._abrir_modal_venta,
        )
        self.boton_registrar_venta.grid(row = 0, column = 2, sticky = "e", padx = (10, 0))

        self.boton_editar_producto = ctk.CTkButton(
            self.franja_superior,
            text = "Editar",
            fg_color = "#2563EB",
            hover_color = "#1D4ED8",
            text_color = "#FFFFFF",
            corner_radius = 8,
            width = 110,
            command = self._abrir_modal_edicion,
        )
        self.boton_editar_producto.grid(row = 0, column = 3, sticky = "e", padx = (10, 0))

        self.boton_baja_producto = ctk.CTkButton(
            self.franja_superior,
            text = "Dar de baja",
            fg_color = "#6B7280",
            hover_color = "#4B5563",
            text_color = "#FFFFFF",
            corner_radius = 8,
            width = 120,
            command = self._dar_de_baja_producto,
        )
        self.boton_baja_producto.grid(row = 0, column = 4, sticky = "e", padx = (10, 0))

        self.combo_filtro_categoria = ctk.CTkComboBox(
            self.franja_superior,
            values = ["Todas", "Protecciones", "Suplementacion", "Otro"],
            width = 170,
            height = 32,
            command = self._al_cambiar_filtro_categoria,
        )
        self.combo_filtro_categoria.grid(row = 0, column = 5, sticky = "e", padx = (10, 0))
        self.combo_filtro_categoria.set("Todas")

        self.contenido_principal = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.contenido_principal.grid(row = 1, column = 0, sticky = "nsew", padx = 24, pady = (0, 24))
        self.contenido_principal.grid_columnconfigure(0, weight = 1)
        self.contenido_principal.grid_rowconfigure(0, weight = 1)

        self.panel_tabla = ctk.CTkFrame(self.contenido_principal, fg_color = "#12151B", corner_radius = 10)
        self.panel_tabla.grid(row = 0, column = 0, sticky = "nsew")
        self.panel_tabla.grid_columnconfigure(0, weight = 1)
        self.panel_tabla.grid_rowconfigure(0, weight = 1)

        self._crear_tabla_base()
        self.cargar_productos()

    def _crear_tabla_base(self):
        columnas = ("nombre", "categoria", "precio", "stock")

        self.tabla_productos = ttk.Treeview(
            self.panel_tabla,
            columns = columnas,
            show = "headings",
            height = 12,
            selectmode = "browse",
        )

        self.scroll_tabla = ttk.Scrollbar(
            self.panel_tabla,
            orient = "vertical",
            command = self.tabla_productos.yview,
        )
        self.tabla_productos.configure(yscrollcommand = self.scroll_tabla.set)

        self.tabla_productos.heading("nombre", text = "Nombre")
        self.tabla_productos.heading("categoria", text = "Categoria")
        self.tabla_productos.heading("precio", text = "Precio")
        self.tabla_productos.heading("stock", text = "Stock")

        self.tabla_productos.column("nombre", width = 260, anchor = "w")
        self.tabla_productos.column("categoria", width = 180, anchor = "center")
        self.tabla_productos.column("precio", width = 140, anchor = "e")
        self.tabla_productos.column("stock", width = 100, anchor = "center")

        self.tabla_productos.grid(row = 0, column = 0, sticky = "nsew", padx = (12, 0), pady = 12)
        self.scroll_tabla.grid(row = 0, column = 1, sticky = "ns", padx = (8, 12), pady = 12)
        self.tabla_productos.bind("<Double-1>", self._al_doble_click_tabla)

    def cargar_productos(self):
        for item in self.tabla_productos.get_children():
            self.tabla_productos.delete(item)

        productos = producto_repo.obtener_todos(self.conn)
        categoria_filtro = self.combo_filtro_categoria.get().strip()

        for producto in productos:
            if categoria_filtro != "Todas" and producto.categoria != categoria_filtro:
                continue

            self.tabla_productos.insert(
                "",
                "end",
                iid = str(producto.id),
                values = (
                    producto.nombre,
                    producto.categoria,
                    f"{producto.precio:.2f}",
                    producto.stock,
                ),
            )

    def _al_cambiar_filtro_categoria(self, _valor):
        self.cargar_productos()

    def _al_doble_click_tabla(self, _evento):
        if self._obtener_id_producto_seleccionado() is None:
            return
        self._abrir_modal_edicion()

    def _al_hacer_click_agregar(self):
        self.ventana_modal_producto = ctk.CTkToplevel(self)
        self.ventana_modal_producto.title("Nuevo producto")
        self.ventana_modal_producto.geometry("520x360")
        self.ventana_modal_producto.resizable(False, False)
        self.ventana_modal_producto.configure(fg_color = "#1A1D23")
        self.ventana_modal_producto.transient(self.winfo_toplevel())
        self.ventana_modal_producto.grab_set()

        self.ventana_modal_producto.grid_columnconfigure(0, weight = 1)
        self.ventana_modal_producto.grid_rowconfigure(1, weight = 1)

        titulo_modal = ctk.CTkLabel(
            self.ventana_modal_producto,
            text = "Crear producto",
            font = ctk.CTkFont(size = 24, weight = "bold"),
            text_color = "#E4E7EB",
        )
        titulo_modal.grid(row = 0, column = 0, sticky = "w", padx = 20, pady = (18, 8))

        contenedor_modal = ctk.CTkFrame(
            self.ventana_modal_producto,
            fg_color = "#12151B",
            corner_radius = 10,
        )
        contenedor_modal.grid(row = 1, column = 0, sticky = "nsew", padx = 20, pady = (0, 20))
        contenedor_modal.grid_columnconfigure(0, weight = 0)
        contenedor_modal.grid_columnconfigure(1, weight = 1)

        etiqueta_nombre = ctk.CTkLabel(
            contenedor_modal,
            text = "Nombre",
            text_color = "#E4E7EB",
            font = ctk.CTkFont(size = 14),
        )
        etiqueta_nombre.grid(row = 0, column = 0, sticky = "w", padx = (16, 10), pady = (18, 10))

        self.entrada_nombre_producto = ctk.CTkEntry(
            contenedor_modal,
            placeholder_text = "Ej: Guantes 12oz",
            height = 34,
        )
        self.entrada_nombre_producto.grid(row = 0, column = 1, sticky = "ew", padx = (0, 16), pady = (18, 10))

        etiqueta_categoria = ctk.CTkLabel(
            contenedor_modal,
            text = "Categoria",
            text_color = "#E4E7EB",
            font = ctk.CTkFont(size = 14),
        )
        etiqueta_categoria.grid(row = 1, column = 0, sticky = "w", padx = (16, 10), pady = 10)

        self.combo_categoria_producto = ctk.CTkComboBox(
            contenedor_modal,
            values = ["Protecciones", "Suplementacion", "Otro"],
            height = 34,
        )
        self.combo_categoria_producto.grid(row = 1, column = 1, sticky = "ew", padx = (0, 16), pady = 10)
        self.combo_categoria_producto.set("Protecciones")

        etiqueta_precio = ctk.CTkLabel(
            contenedor_modal,
            text = "Precio",
            text_color = "#E4E7EB",
            font = ctk.CTkFont(size = 14),
        )
        etiqueta_precio.grid(row = 2, column = 0, sticky = "w", padx = (16, 10), pady = 10)

        self.entrada_precio_producto = ctk.CTkEntry(
            contenedor_modal,
            placeholder_text = "Ej: 29.90",
            height = 34,
        )
        self.entrada_precio_producto.grid(row = 2, column = 1, sticky = "ew", padx = (0, 16), pady = 10)

        etiqueta_stock = ctk.CTkLabel(
            contenedor_modal,
            text = "Stock",
            text_color = "#E4E7EB",
            font = ctk.CTkFont(size = 14),
        )
        etiqueta_stock.grid(row = 3, column = 0, sticky = "w", padx = (16, 10), pady = 10)

        self.entrada_stock_producto = ctk.CTkEntry(
            contenedor_modal,
            placeholder_text = "Ej: 12",
            height = 34,
        )
        self.entrada_stock_producto.grid(row = 3, column = 1, sticky = "ew", padx = (0, 16), pady = 10)

        fila_botones = ctk.CTkFrame(contenedor_modal, fg_color = "transparent")
        fila_botones.grid(row = 4, column = 0, columnspan = 2, sticky = "e", padx = 16, pady = (14, 16))

        boton_cancelar = ctk.CTkButton(
            fila_botones,
            text = "Cancelar",
            fg_color = "#374151",
            hover_color = "#1F2937",
            width = 110,
            command = self._cerrar_modal_producto,
        )
        boton_cancelar.grid(row = 0, column = 0, padx = (0, 10))

        boton_guardar = ctk.CTkButton(
            fila_botones,
            text = "Guardar",
            fg_color = "#EF4444",
            hover_color = "#C0392B",
            width = 110,
            command = self._guardar_producto,
        )
        boton_guardar.grid(row = 0, column = 1)

    def _cerrar_modal_producto(self):
        if hasattr(self, "ventana_modal_producto") and self.ventana_modal_producto.winfo_exists():
            self.ventana_modal_producto.destroy()

    def _guardar_producto(self):
        nombre = self.entrada_nombre_producto.get().strip()
        categoria = self.combo_categoria_producto.get().strip()
        texto_precio = self.entrada_precio_producto.get().strip().replace(",", ".")
        texto_stock = self.entrada_stock_producto.get().strip()

        if not nombre:
            messagebox.showwarning("Validacion", "El nombre es obligatorio.")
            self.entrada_nombre_producto.focus_set()
            return

        if categoria not in ["Protecciones", "Suplementacion", "Otro"]:
            messagebox.showwarning("Validacion", "Selecciona una categoria valida.")
            self.combo_categoria_producto.focus_set()
            return

        try:
            precio = float(texto_precio)
            if precio <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validacion", "El precio debe ser un numero mayor que cero.")
            self.entrada_precio_producto.focus_set()
            return

        try:
            stock = int(texto_stock)
            if stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validacion", "El stock debe ser un entero igual o mayor que cero.")
            self.entrada_stock_producto.focus_set()
            return

        nuevo_producto = Producto(
            id = None,
            nombre = nombre,
            precio = precio,
            stock = stock,
            categoria = categoria,
            activo = 1,
        )

        producto_id = producto_repo.crear(self.conn, nuevo_producto)
        if producto_id is None:
            messagebox.showerror("Error", "No se pudo guardar el producto.")
            return

        self.cargar_productos()
        self._cerrar_modal_producto()
        messagebox.showinfo("Producto creado", "Producto guardado correctamente.")
        if callable(self.on_data_changed):
            self.on_data_changed("productos")

    def _obtener_id_producto_seleccionado(self):
        seleccion = self.tabla_productos.selection()
        if not seleccion:
            return None

        try:
            return int(seleccion[0])
        except (TypeError, ValueError):
            return None

    def _abrir_modal_venta(self):
        producto_id = self._obtener_id_producto_seleccionado()
        if producto_id is None:
            messagebox.showwarning("Seleccion requerida", "Selecciona un producto en la tabla.")
            return

        valores_fila = self.tabla_productos.item(str(producto_id), "values")
        nombre_producto = valores_fila[0] if valores_fila else "Producto"

        self.modal_venta = ctk.CTkToplevel(self)
        self.modal_venta.title("Registrar venta")
        self.modal_venta.geometry("460x280")
        self.modal_venta.resizable(False, False)
        self.modal_venta.configure(fg_color = "#1A1D23")
        self.modal_venta.transient(self.winfo_toplevel())
        self.modal_venta.grab_set()

        self.modal_venta.grid_columnconfigure(0, weight = 1)

        etiqueta_titulo = ctk.CTkLabel(
            self.modal_venta,
            text = "Registrar venta de producto",
            font = ctk.CTkFont(size = 22, weight = "bold"),
            text_color = "#E4E7EB",
        )
        etiqueta_titulo.grid(row = 0, column = 0, sticky = "w", padx = 18, pady = (16, 10))

        contenedor = ctk.CTkFrame(self.modal_venta, fg_color = "#12151B", corner_radius = 10)
        contenedor.grid(row = 1, column = 0, sticky = "nsew", padx = 18, pady = (0, 16))
        contenedor.grid_columnconfigure(1, weight = 1)

        etiqueta_producto = ctk.CTkLabel(contenedor, text = "Producto", text_color = "#E4E7EB")
        etiqueta_producto.grid(row = 0, column = 0, sticky = "w", padx = (14, 10), pady = (14, 8))

        valor_producto = ctk.CTkLabel(contenedor, text = nombre_producto, text_color = "#D1D5DB")
        valor_producto.grid(row = 0, column = 1, sticky = "w", padx = (0, 14), pady = (14, 8))

        etiqueta_cantidad = ctk.CTkLabel(contenedor, text = "Cantidad", text_color = "#E4E7EB")
        etiqueta_cantidad.grid(row = 1, column = 0, sticky = "w", padx = (14, 10), pady = 8)

        self.entrada_cantidad_venta = ctk.CTkEntry(contenedor, placeholder_text = "Ej: 2", height = 32)
        self.entrada_cantidad_venta.grid(row = 1, column = 1, sticky = "ew", padx = (0, 14), pady = 8)

        etiqueta_fecha = ctk.CTkLabel(contenedor, text = "Fecha", text_color = "#E4E7EB")
        etiqueta_fecha.grid(row = 2, column = 0, sticky = "w", padx = (14, 10), pady = 8)

        self.entrada_fecha_venta = ctk.CTkEntry(contenedor, placeholder_text = "YYYY-MM-DD", height = 32)
        self.entrada_fecha_venta.grid(row = 2, column = 1, sticky = "ew", padx = (0, 14), pady = 8)
        self.entrada_fecha_venta.insert(0, date.today().isoformat())

        fila_botones = ctk.CTkFrame(contenedor, fg_color = "transparent")
        fila_botones.grid(row = 3, column = 0, columnspan = 2, sticky = "e", padx = 14, pady = (10, 14))

        boton_cancelar = ctk.CTkButton(
            fila_botones,
            text = "Cancelar",
            fg_color = "#374151",
            hover_color = "#1F2937",
            width = 104,
            command = self._cerrar_modal_venta,
        )
        boton_cancelar.grid(row = 0, column = 0, padx = (0, 8))

        boton_confirmar = ctk.CTkButton(
            fila_botones,
            text = "Confirmar",
            fg_color = "#0EA5A4",
            hover_color = "#0F766E",
            width = 104,
            command = lambda: self._confirmar_registro_venta(producto_id),
        )
        boton_confirmar.grid(row = 0, column = 1)

    def _cerrar_modal_venta(self):
        if hasattr(self, "modal_venta") and self.modal_venta.winfo_exists():
            self.modal_venta.destroy()

    def _confirmar_registro_venta(self, producto_id):
        texto_cantidad = self.entrada_cantidad_venta.get().strip()
        texto_fecha = self.entrada_fecha_venta.get().strip()

        try:
            cantidad = int(texto_cantidad)
            if cantidad <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validacion", "La cantidad debe ser un entero mayor que cero.")
            self.entrada_cantidad_venta.focus_set()
            return

        try:
            datetime.strptime(texto_fecha, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning("Validacion", "La fecha debe estar en formato YYYY-MM-DD.")
            self.entrada_fecha_venta.focus_set()
            return

        ok = producto_repo.registrar_venta(self.conn, producto_id, cantidad, texto_fecha)
        if not ok:
            messagebox.showerror(
                "No se pudo registrar",
                "No se pudo registrar la venta. Revisa el stock disponible.",
            )
            return

        self.cargar_productos()
        self._cerrar_modal_venta()
        messagebox.showinfo("Venta registrada", "Venta registrada y stock actualizado.")
        if callable(self.on_data_changed):
            self.on_data_changed("productos")

    def _abrir_modal_edicion(self):
        producto_id = self._obtener_id_producto_seleccionado()
        if producto_id is None:
            messagebox.showwarning("Seleccion requerida", "Selecciona un producto para editar.")
            return

        valores_fila = self.tabla_productos.item(str(producto_id), "values")
        if not valores_fila:
            messagebox.showerror("Error", "No se pudo leer el producto seleccionado.")
            return

        self.modal_edicion = ctk.CTkToplevel(self)
        self.modal_edicion.title("Editar producto")
        self.modal_edicion.geometry("520x360")
        self.modal_edicion.resizable(False, False)
        self.modal_edicion.configure(fg_color = "#1A1D23")
        self.modal_edicion.transient(self.winfo_toplevel())
        self.modal_edicion.grab_set()

        self.modal_edicion.grid_columnconfigure(0, weight = 1)
        self.modal_edicion.grid_rowconfigure(1, weight = 1)

        titulo_modal = ctk.CTkLabel(
            self.modal_edicion,
            text = "Editar producto",
            font = ctk.CTkFont(size = 24, weight = "bold"),
            text_color = "#E4E7EB",
        )
        titulo_modal.grid(row = 0, column = 0, sticky = "w", padx = 20, pady = (18, 8))

        contenedor = ctk.CTkFrame(self.modal_edicion, fg_color = "#12151B", corner_radius = 10)
        contenedor.grid(row = 1, column = 0, sticky = "nsew", padx = 20, pady = (0, 20))
        contenedor.grid_columnconfigure(1, weight = 1)

        ctk.CTkLabel(contenedor, text = "Nombre", text_color = "#E4E7EB").grid(
            row = 0, column = 0, sticky = "w", padx = (16, 10), pady = (18, 10)
        )
        self.entrada_editar_nombre = ctk.CTkEntry(contenedor, height = 34)
        self.entrada_editar_nombre.grid(row = 0, column = 1, sticky = "ew", padx = (0, 16), pady = (18, 10))

        ctk.CTkLabel(contenedor, text = "Categoria", text_color = "#E4E7EB").grid(
            row = 1, column = 0, sticky = "w", padx = (16, 10), pady = 10
        )
        self.combo_editar_categoria = ctk.CTkComboBox(
            contenedor,
            values = ["Protecciones", "Suplementacion", "Otro"],
            height = 34,
        )
        self.combo_editar_categoria.grid(row = 1, column = 1, sticky = "ew", padx = (0, 16), pady = 10)

        ctk.CTkLabel(contenedor, text = "Precio", text_color = "#E4E7EB").grid(
            row = 2, column = 0, sticky = "w", padx = (16, 10), pady = 10
        )
        self.entrada_editar_precio = ctk.CTkEntry(contenedor, height = 34)
        self.entrada_editar_precio.grid(row = 2, column = 1, sticky = "ew", padx = (0, 16), pady = 10)

        ctk.CTkLabel(contenedor, text = "Stock", text_color = "#E4E7EB").grid(
            row = 3, column = 0, sticky = "w", padx = (16, 10), pady = 10
        )
        self.entrada_editar_stock = ctk.CTkEntry(contenedor, height = 34)
        self.entrada_editar_stock.grid(row = 3, column = 1, sticky = "ew", padx = (0, 16), pady = 10)

        self.entrada_editar_nombre.insert(0, valores_fila[0])
        self.combo_editar_categoria.set(valores_fila[1])
        self.entrada_editar_precio.insert(0, str(valores_fila[2]))
        self.entrada_editar_stock.insert(0, str(valores_fila[3]))

        fila_botones = ctk.CTkFrame(contenedor, fg_color = "transparent")
        fila_botones.grid(row = 4, column = 0, columnspan = 2, sticky = "e", padx = 16, pady = (14, 16))

        ctk.CTkButton(
            fila_botones,
            text = "Cancelar",
            fg_color = "#374151",
            hover_color = "#1F2937",
            width = 110,
            command = self._cerrar_modal_edicion,
        ).grid(row = 0, column = 0, padx = (0, 10))

        ctk.CTkButton(
            fila_botones,
            text = "Guardar cambios",
            fg_color = "#2563EB",
            hover_color = "#1D4ED8",
            width = 130,
            command = lambda: self._guardar_edicion_producto(producto_id),
        ).grid(row = 0, column = 1)

    def _cerrar_modal_edicion(self):
        if hasattr(self, "modal_edicion") and self.modal_edicion.winfo_exists():
            self.modal_edicion.destroy()

    def _guardar_edicion_producto(self, producto_id):
        nombre = self.entrada_editar_nombre.get().strip()
        categoria = self.combo_editar_categoria.get().strip()
        texto_precio = self.entrada_editar_precio.get().strip().replace(",", ".")
        texto_stock = self.entrada_editar_stock.get().strip()

        if not nombre:
            messagebox.showwarning("Validacion", "El nombre es obligatorio.")
            self.entrada_editar_nombre.focus_set()
            return

        if categoria not in ["Protecciones", "Suplementacion", "Otro"]:
            messagebox.showwarning("Validacion", "Selecciona una categoria valida.")
            self.combo_editar_categoria.focus_set()
            return

        try:
            precio = float(texto_precio)
            if precio <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validacion", "El precio debe ser un numero mayor que cero.")
            self.entrada_editar_precio.focus_set()
            return

        try:
            stock = int(texto_stock)
            if stock < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Validacion", "El stock debe ser un entero igual o mayor que cero.")
            self.entrada_editar_stock.focus_set()
            return

        producto_actualizado = Producto(
            id = producto_id,
            nombre = nombre,
            precio = precio,
            stock = stock,
            categoria = categoria,
            activo = 1,
        )

        ok = producto_repo.actualizar(self.conn, producto_actualizado)
        if not ok:
            messagebox.showerror("Error", "No se pudo actualizar el producto.")
            return

        self.cargar_productos()
        self._cerrar_modal_edicion()
        messagebox.showinfo("Producto actualizado", "Cambios guardados correctamente.")

    def _dar_de_baja_producto(self):
        producto_id = self._obtener_id_producto_seleccionado()
        if producto_id is None:
            messagebox.showwarning("Seleccion requerida", "Selecciona un producto para dar de baja.")
            return

        confirmar = messagebox.askyesno(
            "Confirmar baja",
            "Esta accion ocultara el producto del inventario activo. Deseas continuar?",
        )
        if not confirmar:
            return

        ok = producto_repo.eliminar(self.conn, producto_id)
        if not ok:
            messagebox.showerror("Error", "No se pudo dar de baja el producto.")
            return

        self.cargar_productos()
        messagebox.showinfo("Producto dado de baja", "El producto fue dado de baja correctamente.")