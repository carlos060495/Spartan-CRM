import customtkinter as ctk
from repositories import alumno_repo
from datetime import datetime
from repositories import pago_repo, producto_repo
from utils.reporte_pdf import generar_reporte
import tkinter.messagebox as messagebox
import tkinter.simpledialog as simpledialog
from database.database_manager import Pago

class DashboardTab(ctk.CTkFrame):
    def __init__(self, parent, conn, on_data_changed = None):
        super().__init__(parent, fg_color = "#1A1D23")
        self.conn = conn
        self.on_data_changed = on_data_changed
        self._crear_estructura()
        self._crear_tarjetas_metricas()
        self._crear_lista_mora()
        self._cargar_alumnos_mora()
        self._cargar_metricas()

    def refrescar(self):
        self._cargar_alumnos_mora()
        self._cargar_metricas()

    def _crear_estructura(self):
        self.grid_rowconfigure(1, weight = 1)
        self.grid_columnconfigure(0, weight = 1)

        self.franja_superior = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.franja_superior.grid(row = 0, column = 0, sticky = "ew", padx = 24, pady = (24, 16))
        self.franja_superior.grid_columnconfigure(0, weight = 1)

        titulo = ctk.CTkLabel(
            self.franja_superior,
            text = "Dashboard",
            font = ctk.CTkFont(size = 30, weight = "bold"),
            text_color = "#E4E7EB",
        )
        titulo.grid(row = 0, column = 0, sticky = "w")

        btn_reporte = ctk.CTkButton(self.franja_superior, text = "Generar Reporte PDF", fg_color = "#C0392B", hover_color = "#A93226", text_color = "#FFFFFF", width = 180, height = 34, command = self._generar_reporte_pdf)
        btn_reporte.grid(row = 0, column = 1, sticky = "e")

        self.contenido_principal = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.contenido_principal.grid(row = 1, column = 0, sticky = "nsew", padx = 24, pady = (0, 24))
        self.contenido_principal.grid_columnconfigure((0, 1), weight = 1)
        self.contenido_principal.grid_rowconfigure((0, 1), weight = 1)
        self.contenido_principal.grid_rowconfigure(2, weight = 1)

    def _crear_tarjetas_metricas(self):
        # Crea las tarjetas de métricas
        metricas = [{"titulo": "Alumnos Activos", "fila": 0, "col": 0},
                    {"titulo": "Pagados este mes", "fila": 0, "col": 1},
                    {"titulo": "En mora", "fila": 1, "col": 0},
                    {"titulo": "Ingresos del mes", "fila": 1, "col": 1}]
        
        self.tarjetas = {}
        for metrica in metricas:
            # Crea frame tarjeta
            tarjeta = ctk.CTkFrame(self.contenido_principal, fg_color = "#1A1A1A", corner_radius = 8)
            tarjeta.grid(row = metrica["fila"], column = metrica["col"], sticky = "nsew", padx = 8, pady = 8)
            
            # Título metrica
            titulo = ctk.CTkLabel(
                tarjeta,
                text = metrica["titulo"],
                font = ctk.CTkFont(size = 12),
                text_color = "#9CA3AF"
            )
            titulo.pack(pady = (12, 6), padx = 12)
            
            # Valor metrica (etiqueta que luego actualizaremos con datos reales)
            valor = ctk.CTkLabel(
                tarjeta,
                text = "0",
                font = ctk.CTkFont(size = 28, weight = "bold"),
                text_color = "#C0392B"
            )
            valor.pack(pady = (6, 12), padx = 12)
            
            self.tarjetas[metrica["titulo"]] = valor

    def _crear_lista_mora(self):
        # Crea la lista de alumnos en mora
        self.lista_mora_frame = ctk.CTkFrame(self.contenido_principal, fg_color = "#1A1A1A", corner_radius = 8)
        self.lista_mora_frame.grid(row = 2, column = 0, columnspan = 2, sticky = "nsew", padx = 8, pady = 8)
        self.lista_mora_frame.grid_rowconfigure(0, weight = 1)
        self.lista_mora_frame.grid_columnconfigure(0, weight = 1)

        titulo_lista = ctk.CTkLabel(
            self.lista_mora_frame,
            text = "Alumnos sin pagar",
            font = ctk.CTkFont(size = 12),
            text_color = "#9CA3AF"
        )
        titulo_lista.pack(pady = (12, 6), padx = 12)

        self.label_pendientes = ctk.CTkLabel(self.lista_mora_frame, text = "0 pendientes", font = ctk.CTkFont(size = 10, weight = "bold"), text_color = "#FFFFFF", fg_color = "#C0392B", corner_radius = 12, padx = 10, pady = 3)
        self.label_pendientes.pack(pady = (0, 6), padx = 12)
        self.lista_mora = ctk.CTkScrollableFrame(self.lista_mora_frame, fg_color = "#1A1A1A")
        self.lista_mora.pack(fill = "both", expand = True, padx = 12, pady = (0, 12))

    def _cargar_alumnos_mora(self):
        # Limpia la lista actual
        for widget in self.lista_mora.winfo_children():
            widget.destroy()

        alumnos = alumno_repo.obtener_en_mora(self.conn)
        total = len(alumnos)
        self.label_pendientes.configure(text = f"{total} pendientes")

        if total == 0:
            vacio = ctk.CTkLabel(
                self.lista_mora,
                text = "No hay alumnos en mora",
                text_color = "#9CA3AF"
            )
            vacio.pack(pady = 8)
            return
        
        for alumno in alumnos:
            item = ctk.CTkFrame(self.lista_mora, fg_color = "#23262E", corner_radius = 6)
            item.pack(fill = "x", padx = 4, pady = 4)

            item.grid_columnconfigure(1, weight = 1)

            inicial = (alumno.nombre[:1] if alumno.nombre else "?").upper()
            avatar = ctk.CTkLabel(
                item,
                text = inicial,
                width = 32,
                height = 32,
                corner_radius = 16,
                fg_color = "#C0392B",
                text_color = "#FFFFFF",
                font = ctk.CTkFont(size = 14, weight = "bold")
            )
            avatar.grid(row = 0, column = 0, padx = (10, 8), pady = 8, sticky = "w")

            nombre_completo = f"{alumno.nombre} {alumno.apellidos}".strip()
            label_nombre = ctk.CTkLabel(
                item,
                text = nombre_completo,
                anchor = "w",
                text_color = "#E4E7EB",
                font = ctk.CTkFont(size = 13, weight = "bold")
            )
            label_nombre.grid(row = 0, column = 1, padx = (0, 10), pady = 8, sticky = "w")

            texto_modalidad = alumno.modalidad if alumno.modalidad else "Sin modalidad"
            modalidad = ctk.CTkLabel(
                item,
                text = texto_modalidad,
                text_color = "#E5E7EB",
                font = ctk.CTkFont(size = 11, weight = "bold"),
                fg_color = "#1A1D23",
                corner_radius = 10,
                padx = 10,
                pady = 4
            )
            modalidad.grid(row = 0, column = 2, padx = (0, 10), pady = 8, sticky = "e")

            cuota_valor = float(alumno.cuota) if alumno.cuota else 0.0
            cuota_texto = f"€{cuota_valor:.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
            label_cuota = ctk.CTkLabel(item, text = cuota_texto, text_color = "#34D399", font = ctk.CTkFont(size = 12, weight = "bold"))
            label_cuota.grid(row = 0, column = 3, padx = (0, 10), pady = 8, sticky = "e")

            btn_pago = ctk.CTkButton(item, text = "Pago rápido", width = 110, height = 30, fg_color = "#C0392B", hover_color = "#A93226", command = lambda a = alumno: self._pago_rapido(a))
            btn_pago.grid(row = 0, column = 4, padx = (0, 10), pady = 8, sticky = "e")

    def _pago_rapido(self, alumno):
        ventana_pago = ctk.CTkToplevel(self)
        ventana_pago.title("Pago Rápido")
        ventana_pago.geometry("380x320")
        ventana_pago.resizable(False, False)
        ventana_pago.attributes('-topmost', True)
        ventana_pago.grab_set()
        
        # Etiqueta alumno (solo lectura)
        ctk.CTkLabel(
            ventana_pago,
            text = f"Alumno: {alumno.nombre} {alumno.apellidos}",
            font = ctk.CTkFont(size = 13, weight = "bold"),
            text_color = "#E4E7EB"
        ).pack(pady = 12)
        
        # Campo importe
        ctk.CTkLabel(ventana_pago, text = "Importe (€):", text_color = "#9CA3AF").pack(pady = (10, 0))
        entrada_importe = ctk.CTkEntry(ventana_pago, width = 300, fg_color = "#1A1D23", border_color = "#2F3542")
        entrada_importe.insert(0, str(alumno.cuota))
        entrada_importe.pack(pady = 5)
        
        # Combo forma de pago
        ctk.CTkLabel(ventana_pago, text = "Forma de pago:", text_color = "#9CA3AF").pack(pady = (10, 0))
        combo_forma = ctk.CTkComboBox(
            ventana_pago,
            values = ["Efectivo", "Tarjeta", "Transferencia"],
            width = 300,
            fg_color = "#1A1D23",
            button_color = "#C0392B",
            border_color = "#2F3542"
        )
        combo_forma.set("Efectivo")
        combo_forma.pack(pady = 5)
        
        def guardar_pago():
            try:
                importe_str = entrada_importe.get().strip().replace("€", "")
                importe = float(importe_str)
                forma_pago = combo_forma.get()
                
                if importe <= 0:
                    messagebox.showerror("Error", "El importe debe ser mayor a 0.")
                    return
                
                pago = Pago(
                    id = None,
                    alumno_id = alumno.id,
                    fecha = datetime.now().strftime("%Y-%m-%d"),
                    importe = importe,
                    mes = datetime.now().strftime("%Y-%m"),
                    forma_pago = forma_pago,
                    concepto = "Cuota mensual"
                )
                
                pago_repo.crear(self.conn, pago)
                messagebox.showinfo("Éxito", f"Pago de €{importe:.2f} registrado para {alumno.nombre}.")
                ventana_pago.destroy()
                
                self._cargar_alumnos_mora()
                self._cargar_metricas()
                if callable(self.on_data_changed):
                    self.on_data_changed("dashboard")
            except ValueError:
                messagebox.showerror("Error", "Ingresa un importe válido.")
            except Exception as e:
                messagebox.showerror("Error", f"Error al registrar pago: {str(e)}")
        
        # Contenedor para botones lado a lado
        contenedor_botones = ctk.CTkFrame(ventana_pago, fg_color = "transparent")
        contenedor_botones.pack(pady = 16, fill = "x", padx = 20)
        contenedor_botones.grid_columnconfigure((0, 1), weight = 1)
        
        btn_guardar = ctk.CTkButton(
            contenedor_botones,
            text = "Guardar",
            fg_color = "#10B981",
            hover_color = "#059669",
            command = guardar_pago
        )
        btn_guardar.grid(row = 0, column = 0, sticky = "ew", padx = (0, 8))
        
        btn_cancelar = ctk.CTkButton(
            contenedor_botones,
            text = "Cancelar",
            fg_color = "#6B7280",
            hover_color = "#4B5563",
            command = ventana_pago.destroy
        )
        btn_cancelar.grid(row = 0, column = 1, sticky = "ew", padx = (8, 0))

    def _cargar_metricas(self):
        mes_actual = datetime.now().strftime("%Y-%m")
        activos = len(alumno_repo.obtener_todos(self.conn))
        en_mora = len(alumno_repo.obtener_en_mora(self.conn))
        pagos_mes = pago_repo.obtener_por_mes(self.conn, mes_actual)
        pagados_mes = len({p.alumno_id for p in pagos_mes})
        ingresos_pagos = pago_repo.total_mes(self.conn, mes_actual)
        ingresos_ventas = producto_repo.total_ventas_mes(self.conn, mes_actual)
        ingresos_total = ingresos_pagos + ingresos_ventas
        ingresos_texto = f"€{ingresos_total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

        self.tarjetas["Alumnos Activos"].configure(text = str(activos))
        self.tarjetas["Pagados este mes"].configure(text = str(pagados_mes))
        self.tarjetas["En mora"].configure(text = str(en_mora))
        self.tarjetas["Ingresos del mes"].configure(text = ingresos_texto)

    def _generar_reporte_pdf(self):
        # Diálogo para elegir período
        ventana_periodo = ctk.CTkToplevel(self)
        ventana_periodo.title("Generar Reporte")
        ventana_periodo.geometry("300x200")
        ventana_periodo.resizable(False, False)
        
        ctk.CTkLabel(ventana_periodo, text = "Mes Inicio (YYYY-MM):", font = ctk.CTkFont(size = 12)).pack(pady = (10, 0))
        entrada_inicio = ctk.CTkEntry(ventana_periodo, width = 200)
        entrada_inicio.pack(pady = 5)
        entrada_inicio.insert(0, datetime.now().strftime("%Y-%m"))
        
        ctk.CTkLabel(ventana_periodo, text = "Mes Fin (YYYY-MM):", font = ctk.CTkFont(size = 12)).pack(pady = (10, 0))
        entrada_fin = ctk.CTkEntry(ventana_periodo, width = 200)
        entrada_fin.pack(pady = 5)
        entrada_fin.insert(0, datetime.now().strftime("%Y-%m"))
        
        def generar():
            mes_inicio = entrada_inicio.get().strip()
            mes_fin = entrada_fin.get().strip()
            
            if not mes_inicio or not mes_fin:
                messagebox.showerror("Error", "Completa ambos campos.")
                return
            
            try:
                ruta = generar_reporte(self.conn, mes_inicio, mes_fin)
                messagebox.showinfo("Éxito", f"Reporte generado en:\n{ruta}")
                ventana_periodo.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al generar reporte:\n{str(e)}")
        
        btn_generar = ctk.CTkButton(ventana_periodo, text = "Generar", fg_color = "#C0392B", hover_color = "#A93226", command = generar)
        btn_generar.pack(pady = 15)