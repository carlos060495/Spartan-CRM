import customtkinter as ctk
import tkinter as tk
from tkinter import ttk
from datetime import datetime, date
from database.database_manager import Gasto
from repositories.pago_repo import total_mes as total_pagos
from repositories.gasto_repo import total_mes as total_gastos, crear as crear_gasto, obtener_por_mes as obtener_gastos_por_mes, actualizar as actualizar_gasto
from repositories.producto_repo import total_ventas_mes
from tkinter import messagebox



class FinanzasTab(ctk.CTkFrame):
    def __init__(self, parent, conn):
        super().__init__(parent, fg_color = "#1A1D23")
        self.conn = conn
        self._crear_estructura()

    def _formatear_moneda_eur(self, valor):
        texto = f"{float(valor):,.2f}"
        texto = texto.replace(",", "_").replace(".", ",").replace("_", ".")
        return f"€{texto}"

    def _parsear_importe_eur(self, texto):
        limpio = texto.strip().replace("€", "").replace(".", "").replace(",", ".")
        return float(limpio)

    def _crear_estructura(self):
        self.grid_rowconfigure(1, weight = 1)
        self.grid_columnconfigure(0, weight = 1)

        self.franja_superior = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.franja_superior.grid(row = 0, column = 0, sticky = "ew", padx = 24, pady = (24, 16))
        self.franja_superior.grid_columnconfigure(0, weight = 1)

        titulo = ctk.CTkLabel(
            self.franja_superior,
            text = "Finanzas",
            font = ctk.CTkFont(size = 30, weight = "bold"),
            text_color = "#E4E7EB",
        )
        titulo.grid(row = 0, column = 0, sticky = "w")

        meses = [self._obtener_mes_desde_hoy(i) for i in range(6)]
        self.mes_seleccionado = ctk.StringVar(value = meses[0])
        self.selector_mes = ctk.CTkComboBox(self.franja_superior, values = meses, variable = self.mes_seleccionado, width = 140, command = self._al_cambiar_mes)
        self.selector_mes.grid(row = 0, column = 1, sticky = "e", padx = (0, 8))

        self.contenido_principal = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.contenido_principal.grid(row = 1, column = 0, sticky = "nsew", padx = 24, pady = (0, 24))
        self.contenido_principal.grid_columnconfigure((0, 1), weight = 1)
        self.contenido_principal.grid_rowconfigure((0, 1), weight = 1)

        self._crear_panel_ingresos()
        self._crear_panel_balance()
        self._crear_panel_gastos()
        self._cargar_datos_mes(self.mes_seleccionado.get())



    def _crear_panel_base(self, fila, columna, titulo, subtitulo, color_fondo = "#12151B", columnspan = 1):
        panel = ctk.CTkFrame(self.contenido_principal, fg_color = color_fondo, corner_radius = 12)
        panel.grid(row = fila, column = columna, columnspan = columnspan, sticky = "nsew", padx = 8, pady = 4)
        panel.grid_columnconfigure(0, weight = 1)

        etiqueta_titulo = ctk.CTkLabel(
            panel,
            text = titulo,
            font = ctk.CTkFont(size = 20, weight = "bold"),
            text_color = "#E4E7EB",
        )
        etiqueta_titulo.grid(row = 0, column = 0, sticky = "w", padx = 18, pady = (18, 4))

        etiqueta_subtitulo = ctk.CTkLabel(
            panel,
            text = subtitulo,
            font = ctk.CTkFont(size = 13),
            text_color = "#9CA3AF",
            justify = "left",
            wraplength = 300,
        )
        etiqueta_subtitulo.grid(row = 1, column = 0, sticky = "w", padx = 18, pady = (0, 16))

        return panel

    def _crear_panel_ingresos(self):
        panel = self._crear_panel_base(
            1,
            0,
            "Ingresos",
            "Aquí se mostrarán los pagos de alumnos y las ventas de productos del mes.",
        )

        self.tabla_pagos = self._crear_tabla_treeview(
            panel,
            row = 2,
            titulo = "Pagos del mes",
            columnas = ("fecha", "alumno", "concepto", "importe", "forma_pago"),
            anchos = (92, 170, 120, 82, 92),
        )

        self.tabla_ventas = self._crear_tabla_treeview(
            panel,
            row = 4,
            titulo = "Ventas del mes",
            columnas = ("fecha", "producto", "cantidad", "importe_total"),
            anchos = (92, 80, 70, 110),
        )

    def _crear_panel_balance(self):
        panel = self._crear_panel_base(
            0,
            0,
            "Balance",
            "Este bloque resumirá el total de ingresos, gastos y el resultado final.",
            color_fondo = "#151922",
            columnspan = 2
        )

        self.etiqueta_balance_valor = ctk.CTkLabel(
            panel,
            text = "€0,00",
            font = ctk.CTkFont(size = 34, weight = "bold"),
            text_color = "#22C55E",
        )
        self.etiqueta_balance_valor.grid(row = 2, column = 0, sticky = "w", padx = 18, pady = (0, 8))

        self.etiqueta_balance_detalle = ctk.CTkLabel(
            panel,
            text = "Ingresos: €0,00 | Gastos: €0,00",
            font = ctk.CTkFont(size = 13),
            text_color = "#9CA3AF",
        )
        self.etiqueta_balance_detalle.grid(row = 3, column = 0, sticky = "w", padx = 18, pady = (0, 18))

    def _crear_panel_gastos(self):
        panel = self._crear_panel_base(
            1,
            1,
            "Gastos",
            "Aquí aparecerán los gastos del mes y, más adelante, el botón para añadir nuevos.",
        )

        # Contenedor para los botones superiores
        contenedor_botones_superiores = ctk.CTkFrame(panel, fg_color = "transparent")
        contenedor_botones_superiores.grid(row = 2, column = 0, sticky = "ew", padx = 18, pady = (0, 12))
        contenedor_botones_superiores.grid_columnconfigure(0, weight = 1)
        contenedor_botones_superiores.grid_columnconfigure(1, weight = 1)

        boton_agregar_gasto = ctk.CTkButton(
            contenedor_botones_superiores,
            text = "+Añadir gasto",
            fg_color = "#C0392B",
            hover_color = "#A93226",
            command = self._abrir_formulario_gasto,
        )
        boton_agregar_gasto.grid(row = 0, column = 0, sticky = "ew", padx = (0, 6))

        self.tabla_gastos = self._crear_tabla_treeview(
            panel,
            row = 3,
            titulo = "Gastos del mes",
            columnas = ("fecha", "categoria", "descripcion", "importe"),
            anchos = (92, 88, 140, 90),
        )
        
        # Contenedor para botones de acción sobre tabla
        contenedor_botones_inferiores = ctk.CTkFrame(panel, fg_color = "transparent")
        contenedor_botones_inferiores.grid(row = 4, column = 0, sticky = "ew", padx = 18, pady = (12, 0))
        contenedor_botones_inferiores.grid_columnconfigure(0, weight = 1)
        contenedor_botones_inferiores.grid_columnconfigure(1, weight = 1)

        boton_editar_gasto = ctk.CTkButton(
            contenedor_botones_inferiores,
            text = "Editar gasto",
            fg_color = "#1A1D23",
            hover_color = "#2C2F36",
            command = self._abrir_formulario_editar_gasto
        )
        boton_editar_gasto.grid(row = 0, column = 0, sticky = "ew", padx = (0, 6))

        boton_eliminar_gasto = ctk.CTkButton(
            contenedor_botones_inferiores,
            text = "Eliminar gasto",
            fg_color = "#1A1D23",
            hover_color = "#2C2F36",
            command = self._eliminar_gasto_seleccionado
        )
        boton_eliminar_gasto.grid(row = 0, column = 1, sticky = "ew", padx = (6, 0))

    def _al_cambiar_mes(self, mes):
        # Aquí se implementa la lógica para actualizar datos según el mes seleccionado
        self._cargar_datos_mes(mes = mes)

    def refrescar(self):
        self._cargar_datos_mes(self.mes_seleccionado.get())

    def _cargar_datos_mes(self, mes):
        # Aquí se implementaría la lógica para cargar los datos de ingresos, gastos y balance del mes seleccionado
        ingresos_pagos = float(total_pagos(self.conn, mes) or 0.0)
        ingresos_ventas = float(total_ventas_mes(self.conn, mes) or 0.0)
        gastos = float(total_gastos(self.conn, mes) or 0.0)

        ingresos_totales = ingresos_pagos + ingresos_ventas
        balance = ingresos_totales - gastos

        self.etiqueta_balance_valor.configure(text = self._formatear_moneda_eur(balance), text_color = "#22C55E" if balance >= 0 else "#EF4444")
        self.etiqueta_balance_detalle.configure(text = f"Ingresos: {self._formatear_moneda_eur(ingresos_totales)} | Gastos: {self._formatear_moneda_eur(gastos)}")

        self._cargar_tabla_pagos(mes = mes)
        self._cargar_tabla_ventas(mes = mes)
        self._cargar_tabla_gastos(mes = mes)

    def _crear_tabla_treeview(self, parent, row, titulo, columnas, anchos):
        contenedor = ctk.CTkFrame(parent, fg_color = "#1A1D23")
        contenedor.grid(row = row, column = 0, sticky = "nsew", padx = 18, pady = (0, 14))
        contenedor.grid_columnconfigure(0, weight = 1)
        contenedor.grid_rowconfigure(1, weight = 1)  # Permitir que marco_tabla se expanda verticalmente

        etiqueta = ctk.CTkLabel(
            contenedor,
            text = titulo,
            font = ctk.CTkFont(size = 15, weight = "bold"),
            text_color = "#E4E7EB",
        )
        etiqueta.grid(row = 0, column = 0, sticky = "w", pady = (0, 8))

        marco_tabla = ctk.CTkFrame(contenedor, fg_color = "#11151B", corner_radius = 10)
        marco_tabla.grid(row = 1, column = 0, sticky = "nsew")
        marco_tabla.grid_columnconfigure(0, weight = 1)
        marco_tabla.grid_rowconfigure(0, weight = 1)

        tabla = ttk.Treeview(marco_tabla, columns = columnas, show = "headings", height = 5)
        estilo = ttk.Style()
        estilo.theme_use("default")
        estilo.configure(
            "Treeview",
            background = "#11151B",
            fieldbackground = "#11151B",
            foreground = "#E4E7EB",
            rowheight = 24,
            bordercolor = "#11151B",
            borderwidth = 0,
        )
        estilo.configure("Treeview.Heading", background = "#1A1D23", foreground = "#E4E7EB", relief = "flat")

        for columna, ancho in zip(columnas, anchos):
            tabla.heading(columna, text = columna.replace("_", " ").title())
            tabla.column(columna, width = ancho, anchor = "w", stretch = True)

        scrollbar = ttk.Scrollbar(marco_tabla, orient = "vertical", command = tabla.yview)
        tabla.configure(yscrollcommand = scrollbar.set)

        tabla.grid(row = 0, column = 0, sticky = "nsew")
        scrollbar.grid(row = 0, column = 1, sticky = "ns")

        return tabla

    def _limpiar_tabla(self, tabla):
        for item in tabla.get_children():
            tabla.delete(item)

    def _cargar_tabla_pagos(self, mes):
        self._limpiar_tabla(self.tabla_pagos)
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT
                p.fecha,
                COALESCE(TRIM(a.nombre || ' ' || a.apellidos), 'Alumno #' || p.alumno_id) AS alumno,
                p.concepto,
                p.importe,
                p.forma_pago
            FROM pagos p
            LEFT JOIN alumnos a ON a.id = p.alumno_id
            WHERE substr(p.fecha, 1, 7) = ?
            ORDER BY p.fecha DESC
            """,
            (mes,),
        )

        for fila in cursor.fetchall():
            self.tabla_pagos.insert(
                "",
                "end",
                values = (fila["fecha"], fila["alumno"], fila["concepto"], self._formatear_moneda_eur(fila["importe"]), fila["forma_pago"]),
            )

    def _cargar_tabla_ventas(self, mes):
        cursor = self.conn.cursor()
        self._limpiar_tabla(self.tabla_ventas)
        cursor.execute(
            "SELECT vp.fecha, COALESCE(p.nombre, 'Producto #' || vp.producto_id) AS producto, vp.cantidad, vp.importe_total FROM ventas_productos vp LEFT JOIN productos p ON p.id = vp.producto_id WHERE substr(vp.fecha, 1, 7) = ? ORDER BY vp.fecha DESC",
            (mes,),
        )
        for fila in cursor.fetchall():
            self.tabla_ventas.insert("", "end", values = (fila["fecha"], fila["producto"], fila["cantidad"], self._formatear_moneda_eur(fila["importe_total"])),)
            
    def _cargar_tabla_gastos(self, mes):
        self._limpiar_tabla(self.tabla_gastos)
        for gasto in obtener_gastos_por_mes(self.conn, mes):
            self.tabla_gastos.insert(
                "",
                "end",
                values = (gasto.fecha, gasto.categoria, gasto.descripcion, self._formatear_moneda_eur(gasto.importe)),
            )

    def _abrir_formulario_gasto(self):
        ventana = ctk.CTkToplevel(self)
        ventana.title("Añadir gasto")
        ventana.geometry("420x320")
        ventana.resizable(False, False)
        ventana.grab_set()

        contenedor = ctk.CTkFrame(ventana, fg_color = "#1A1D23")
        contenedor.pack(fill = "both", expand = True, padx = 20, pady = 20)
        contenedor.grid_columnconfigure(1, weight = 1)

        ctk.CTkLabel(contenedor, text = "Fecha (YYYY-MM-DD)", text_color = "#E4E7EB").grid(row = 0, column = 0, sticky = "w", pady = (0, 8))
        entrada_fecha = ctk.CTkEntry(contenedor)
        entrada_fecha.insert(0, date.today().isoformat())
        entrada_fecha.grid(row = 0, column = 1, sticky = "ew", pady = (0, 8))

        ctk.CTkLabel(contenedor, text = "Categoría", text_color = "#E4E7EB").grid(row = 1, column = 0, sticky = "w", pady = (0, 8))
        categoria_var = ctk.StringVar(value = "Otro")
        selector_categoria = ctk.CTkComboBox(
            contenedor,
            values = ["Alquiler", "Servicios", "Material", "Marketing", "Otro"],
            variable = categoria_var,
        )
        selector_categoria.grid(row = 1, column = 1, sticky = "ew", pady = (0, 8))

        ctk.CTkLabel(contenedor, text = "Descripción", text_color = "#E4E7EB").grid(row = 2, column = 0, sticky = "w", pady = (0, 8))
        entrada_descripcion = ctk.CTkEntry(contenedor)
        entrada_descripcion.grid(row = 2, column = 1, sticky = "ew", pady = (0, 8))

        ctk.CTkLabel(contenedor, text = "Importe", text_color = "#E4E7EB").grid(row = 3, column = 0, sticky = "w", pady = (0, 8))
        entrada_importe = ctk.CTkEntry(contenedor)
        entrada_importe.grid(row = 3, column = 1, sticky = "ew", pady = (0, 8))

        mensaje_error = ctk.CTkLabel(contenedor, text = "", text_color = "#EF4444")
        mensaje_error.grid(row = 4, column = 0, columnspan = 2, sticky = "w", pady = (4, 8))

        def guardar():
            fecha = entrada_fecha.get().strip()
            categoria = categoria_var.get().strip()
            descripcion = entrada_descripcion.get().strip()
            importe_texto = entrada_importe.get().strip()

            try:
                datetime.strptime(fecha, "%Y-%m-%d")
                importe = self._parsear_importe_eur(importe_texto)
            except ValueError:
                mensaje_error.configure(text = "Revisa la fecha o el importe.")
                return

            if not descripcion or importe <= 0:
                mensaje_error.configure(text = "Completa descripción e importe mayor que cero.")
                return

            gasto = Gasto(None, fecha, categoria, descripcion, importe)
            nuevo_id = crear_gasto(self.conn, gasto)
            if nuevo_id:
                ventana.destroy()
                self._cargar_datos_mes(self.mes_seleccionado.get())
            else:
                mensaje_error.configure(text = "No se pudo guardar el gasto.")

        ctk.CTkButton(contenedor, text = "Guardar", fg_color = "#C0392B", hover_color = "#A93226", command = guardar).grid(row = 5, column = 0, columnspan = 2, sticky = "ew", pady = (8, 0))

    def _obtener_mes_desde_hoy(self, meses_atras):
        hoy = date.today().replace(day = 1)
        anio = hoy.year
        mes = hoy.month - meses_atras

        while mes <= 0:
            mes = mes + 12
            anio = anio - 1

        return f"{anio:04d}-{mes:02d}"

    def _abrir_formulario_editar_gasto(self):
        fila_seleccionada = self.tabla_gastos.selection()
        if not fila_seleccionada:
            messagebox.showwarning("Advertencia", "Selecciona un gasto para editar.")
            return
        
        # Capturar valores de la fila seleccionada
        item = fila_seleccionada[0]
        valores = self.tabla_gastos.item(item, "values")
        fecha, categoria, descripcion, importe_str = valores
        
        # Remover formato de moneda europea (€1.234,56) del importe
        importe = self._parsear_importe_eur(importe_str)
        
        # Obtener el ID del gasto desde la BD
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id FROM gastos WHERE fecha = ? AND categoria = ? AND descripcion = ? LIMIT 1",
            (fecha, categoria, descripcion)
        )
        resultado = cursor.fetchone()
        if not resultado:
            messagebox.showerror("Error", "No se encontró el gasto en la BD.")
            return
        gasto_id = resultado["id"]
        
        # Crear modal para editar
        ventana = ctk.CTkToplevel(self)
        ventana.title("Editar gasto")
        ventana.geometry("420x320")
        ventana.resizable(False, False)
        ventana.grab_set()
        
        contenedor = ctk.CTkFrame(ventana, fg_color = "#1A1D23")
        contenedor.pack(fill = "both", expand = True, padx = 20, pady = 20)
        contenedor.grid_columnconfigure(1, weight = 1)
        
        # Campo Fecha (precargado)
        ctk.CTkLabel(contenedor, text = "Fecha (YYYY-MM-DD)", text_color = "#E4E7EB").grid(row = 0, column = 0, sticky = "w", pady = (0, 8))
        entrada_fecha = ctk.CTkEntry(contenedor)
        entrada_fecha.insert(0, fecha)
        entrada_fecha.grid(row = 0, column = 1, sticky = "ew", pady = (0, 8))
        
        # Campo Categoría (precargado)
        ctk.CTkLabel(contenedor, text = "Categoría", text_color = "#E4E7EB").grid(row = 1, column = 0, sticky = "w", pady = (0, 8))
        categoria_var = ctk.StringVar(value = categoria)
        selector_categoria = ctk.CTkComboBox(
            contenedor,
            values = ["Alquiler", "Servicios", "Material", "Marketing", "Otro"],
            variable = categoria_var,
        )
        selector_categoria.grid(row = 1, column = 1, sticky = "ew", pady = (0, 8))
        
        # Campo Descripción (precargado)
        ctk.CTkLabel(contenedor, text = "Descripción", text_color = "#E4E7EB").grid(row = 2, column = 0, sticky = "w", pady = (0, 8))
        entrada_descripcion = ctk.CTkEntry(contenedor)
        entrada_descripcion.insert(0, descripcion)
        entrada_descripcion.grid(row = 2, column = 1, sticky = "ew", pady = (0, 8))
        
        # Campo Importe (precargado)
        ctk.CTkLabel(contenedor, text = "Importe", text_color = "#E4E7EB").grid(row = 3, column = 0, sticky = "w", pady = (0, 8))
        entrada_importe = ctk.CTkEntry(contenedor)
        entrada_importe.insert(0, self._formatear_moneda_eur(importe).replace("€", ""))
        entrada_importe.grid(row = 3, column = 1, sticky = "ew", pady = (0, 8))
        
        # Etiqueta para mostrar errores
        mensaje_error = ctk.CTkLabel(contenedor, text = "", text_color = "#EF4444")
        mensaje_error.grid(row = 4, column = 0, columnspan = 2, sticky = "w", pady = (4, 8))
        
        def guardar():
            fecha_nueva = entrada_fecha.get().strip()
            categoria_nueva = categoria_var.get().strip()
            descripcion_nueva = entrada_descripcion.get().strip()
            importe_nueva_texto = entrada_importe.get().strip()
            
            try:
                datetime.strptime(fecha_nueva, "%Y-%m-%d")
                importe_nueva = self._parsear_importe_eur(importe_nueva_texto)
            except ValueError:
                mensaje_error.configure(text = "Revisa la fecha o el importe.")
                return
            
            if not descripcion_nueva or importe_nueva <= 0:
                mensaje_error.configure(text = "Completa descripción e importe mayor que cero.")
                return
            
            # Crear objeto Gasto con los datos nuevos
            gasto_actualizado = Gasto(gasto_id, fecha_nueva, categoria_nueva, descripcion_nueva, importe_nueva)
            
            # Llamar a gasto_repo.actualizar() para persistir cambios en BD
            exito = actualizar_gasto(self.conn, gasto_actualizado)
            
            if exito:
                ventana.destroy()
                self._cargar_datos_mes(self.mes_seleccionado.get())
            else:
                mensaje_error.configure(text = "No se pudo guardar los cambios.")
        
        ctk.CTkButton(contenedor, text = "Guardar cambios", fg_color = "#C0392B", hover_color = "#A93226", command = guardar).grid(row = 5, column = 0, columnspan = 2, sticky = "ew", pady = (8, 0))

    def _eliminar_gasto_seleccionado(self):
        fila_seleccionada = self.tabla_gastos.selection()
        if not fila_seleccionada:
            messagebox.showwarning("Advertencia", "Selecciona un gasto para eliminar.")
            return
        
        item = fila_seleccionada[0]
        valores = self.tabla_gastos.item(item, "values")
        fecha, categoria, descripcion, importe_str = valores
        
        # Obtener el ID del gasto desde la BD
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT id FROM gastos WHERE fecha = ? AND categoria = ? AND descripcion = ? LIMIT 1",
            (fecha, categoria, descripcion)
        )
        resultado = cursor.fetchone()
        if not resultado:
            messagebox.showerror("Error", "No se encontró el gasto en la BD.")
            return
        gasto_id = resultado["id"]
        
        # Confirmar eliminación
        confirmacion = messagebox.askyesno("Confirmar eliminación", f"¿Estás seguro de eliminar el gasto '{descripcion}'?")
        if confirmacion:
            cursor.execute("DELETE FROM gastos WHERE id = ?", (gasto_id,))
            self.conn.commit()
            self._cargar_datos_mes(self.mes_seleccionado.get())