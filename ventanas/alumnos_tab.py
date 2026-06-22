import customtkinter as ctk
from tkinter import messagebox
import importlib

import repositories.alumno_repo as alumno_repo
import repositories.servicio_repo as servicio_repo
from database.database_manager import Alumno


def _obtener_dateentry_cls():
    try:
        return importlib.import_module("tkcalendar").DateEntry
    except Exception:
        return None

ANCHO_COLUMNAS = {
    "Nombre": 120,
    "Apellidos": 120,
    "Tel": 100,
    "Modalidad": 110,
    "Frecuencia": 110,
    "Cuota": 100,
    "Próximo pago": 130,
    "Estado": 80
}

class AlumnosTab(ctk.CTkFrame):
    def __init__(self, parent, conn):
        super().__init__(parent, fg_color = "#1A1D23")
        self.conn = conn
        self.alumno_seleccionado_id = None
        self.alumnos_visibles = []
        self._modal_abierta = None
        self._crear_estructura()
        self._cargar_alumnos_iniciales()

    def _formatear_moneda_eur(self, valor):
        texto = f"{float(valor):,.2f}"
        texto = texto.replace(",", "_").replace(".", ",").replace("_", ".")
        return f"€{texto}"

    def _crear_estructura(self):
        self.grid_rowconfigure(1, weight = 1)
        self.grid_columnconfigure(0, weight = 1)

        self.franja_superior = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.franja_superior.grid(row = 0, column = 0, sticky = "ew", padx = 24, pady = (24, 16))
        self.franja_superior.grid_columnconfigure(0, weight = 1)
        self.franja_superior.grid_columnconfigure(1, weight = 0)
        self.franja_superior.grid_columnconfigure(2, weight = 0)
        self.franja_superior.grid_columnconfigure(3, weight = 0)
        

        titulo = ctk.CTkLabel(
            self.franja_superior,
            text = "Alumnos",
            font = ctk.CTkFont(size = 30, weight = "bold"),
            text_color = "#E4E7EB",
        )
        titulo.grid(row = 0, column = 0, sticky = "w")

        self.entry_busqueda = ctk.CTkEntry(
            self.franja_superior, 
            placeholder_text = "Buscar alumno...", 
            width = 220,
            border_color = "#2F3542",
            fg_color = "#252932"
        )
        self.entry_busqueda.grid(row = 0, column = 1, padx = (16, 16), sticky = "e")
        self.entry_busqueda.bind("<KeyRelease>", self._on_busqueda_change)
        modalidades = ["Todos", "Boxeo", "K1", "MMA", "Grappling", "Cardio Fight", "BJJ", "Otro"]

        self.combo_modalidad = ctk.CTkComboBox(
            self.franja_superior, 
            values = modalidades, 
            width = 160, 
            state = "readonly",
            border_color = "#2F3542",
            fg_color = "#252932",
            button_color = "#EF4444",
            button_hover_color = "#DC2626"
        )
        self.combo_modalidad.set("Todos")
        self.combo_modalidad.configure(command = self._on_filtro_modalidad_change)
        self.combo_modalidad.grid(row = 0, column = 2, padx = (0, 12), sticky = "e")

        self.combo_estado = ctk.CTkComboBox(
            self.franja_superior,
            values = ["Todos", "Activos", "Inactivos"],
            width = 130,
            state = "readonly",
            border_color = "#2F3542",
            fg_color = "#252932",
            button_color = "#EF4444",
            button_hover_color = "#DC2626",
        )
        self.combo_estado.set("Todos")
        self.combo_estado.configure(command = self._on_filtro_estado_change)
        self.combo_estado.grid(row = 0, column = 3, sticky = "e")


        self.contenido_principal = ctk.CTkFrame(self, fg_color = "#1A1D23", corner_radius = 0)
        self.contenido_principal.grid(row = 1, column = 0, sticky = "nsew", padx = 24, pady = (0, 24))
        self.contenido_principal.grid_columnconfigure(0, weight = 1)

        columnas = ["Nombre", "Apellidos", "Tel", "Modalidad", "Frecuencia", "Cuota", "Próximo pago", "Estado"]
        self.columnas = columnas

        self.encabezados_frame = ctk.CTkFrame(self.contenido_principal, fg_color = "#252932")
        self.encabezados_frame.grid(row = 0, column = 0, sticky = "ew")

        for i, texto in enumerate(columnas):
            minsize = ANCHO_COLUMNAS.get(texto, 100)
            self.encabezados_frame.grid_columnconfigure(i, weight = 1, minsize = minsize)
            lbl = ctk.CTkLabel(
                self.encabezados_frame,
                text = texto,
                font = ctk.CTkFont(size = 14, weight = "bold"),
                text_color = "#E4E7EB",
                anchor = "w"
            )
            lbl.grid(row = 0, column = i, padx = 8, pady = 12, sticky = "ew")


        self.tabla_alumnos = ctk.CTkScrollableFrame(
            self.contenido_principal,
            fg_color = "#1A1D23",
            corner_radius = 0
        )
        self.tabla_alumnos.grid(row = 1, column = 0, sticky = "nsew")
        for i in range(len(columnas)):
            self.tabla_alumnos.grid_columnconfigure(i, weight = 1)
        self.contenido_principal.grid_rowconfigure(1, weight = 1)


        self.frame_botones = ctk.CTkFrame(self.contenido_principal, fg_color = "#1A1D23")
        self.frame_botones.grid(row = 2, column = 0, sticky = "ew", pady = (12, 0))
        self.frame_botones.grid_columnconfigure((0, 1, 2, 3), weight = 0)
        self.frame_botones.grid_columnconfigure(4, weight = 1)  # empuja los botones a la izquierda

        btn_anadir = ctk.CTkButton(
            self.frame_botones,
            text = "Añadir",
            width = 120,
            fg_color = "#10B981",
            hover_color = "#059669",
            font = ctk.CTkFont(size = 14, weight = "bold"),
            command = self._abrir_modal_nuevo_alumno,
        )
        btn_anadir.grid(row = 0, column = 0, padx = (0, 16))

        btn_editar = ctk.CTkButton(
            self.frame_botones,
            text = "Editar",
            width = 120,
            fg_color = "#F59E0B",
            hover_color = "#D97706",
            font = ctk.CTkFont(size = 14, weight = "bold"),
            command = self._editar_alumno_seleccionado,
        )
        btn_editar.grid(row = 0, column = 1, padx = (0, 16))

        self.btn_desactivar = ctk.CTkButton(
            self.frame_botones,
            text = "Desactivar",
            width = 120,
            fg_color = "#DC2626",
            hover_color = "#B91C1C",
            font = ctk.CTkFont(size = 14, weight = "bold"),
            command = self._dar_baja_alumno_seleccionado,
        )
        self.btn_desactivar.grid(row = 0, column = 2, padx = (0, 16))

        self.btn_reactivar = ctk.CTkButton(
            self.frame_botones,
            text = "Reactivar",
            width = 120,
            fg_color = "#2563EB",
            hover_color = "#1D4ED8",
            font = ctk.CTkFont(size = 14, weight = "bold"),
            command = self._reactivar_alumno_seleccionado,
        )
        self.btn_reactivar.grid(row = 0, column = 3)

        self._actualizar_botones_estado()

    def _cargar_alumnos_iniciales(self):
        self._aplicar_filtros()

    def _on_busqueda_change(self, _event):
        self._aplicar_filtros()

    def _on_filtro_modalidad_change(self, _seleccion):
        self._aplicar_filtros()

    def _on_filtro_estado_change(self, _seleccion):
        self._actualizar_botones_estado()
        self._aplicar_filtros()

    def refrescar(self):
        self._aplicar_filtros()

    def _estado_repo_desde_ui(self):
        estado_ui = self.combo_estado.get().strip()
        if estado_ui == "Inactivos":
            return "inactivos"
        if estado_ui == "Activos":
            return "activos"
        return "todos"

    def _contiene_modalidad(self, modalidad_alumno, modalidad_filtro):
        if not modalidad_alumno:
            return False
        modalidades = [m.strip().lower() for m in str(modalidad_alumno).split("/") if m.strip()]
        return modalidad_filtro.strip().lower() in modalidades

    def _actualizar_botones_estado(self):
        estado_ui = self.combo_estado.get().strip()
        if estado_ui == "Activos":
            self.btn_desactivar.grid()
            self.btn_reactivar.grid_remove()
            return
        if estado_ui == "Inactivos":
            self.btn_desactivar.grid_remove()
            self.btn_reactivar.grid()
            return
        self.btn_desactivar.grid()
        self.btn_reactivar.grid()

    def _aplicar_filtros(self):
        texto = self.entry_busqueda.get().strip()
        estado_repo = self._estado_repo_desde_ui()
        if texto:
            alumnos = alumno_repo.buscar(self.conn, texto, estado = estado_repo)
        else:
            alumnos = alumno_repo.obtener_todos(self.conn, estado = estado_repo)

        modalidad = self.combo_modalidad.get().strip()
        if modalidad and modalidad != "Todos":
            alumnos = [a for a in alumnos if self._contiene_modalidad(a.modalidad, modalidad)]

        self.cargar_alumnos(alumnos)

    def cargar_alumnos(self, alumnos):
        self.alumnos_visibles = alumnos
        for widget in self.tabla_alumnos.winfo_children():
            widget.destroy()

        if self.alumno_seleccionado_id is not None and not any(a.id == self.alumno_seleccionado_id for a in alumnos):
            self.alumno_seleccionado_id = None

        if not alumnos:
            vacio = ctk.CTkLabel(
                self.tabla_alumnos,
                text = "No hay alumnos para mostrar",
                text_color = "#9CA3AF",
                font = ctk.CTkFont(size = 13),
            )
            vacio.grid(row = 0, column = 0, padx = 10, pady = 12, sticky = "w")
            return

        for i, alumno in enumerate(alumnos):
            color_fila = "#252932" if i % 2 == 0 else "#1E2229"
            if self.alumno_seleccionado_id == alumno.id:
                color_fila = "#3B2A2F"

            fila_frame = ctk.CTkFrame(self.tabla_alumnos, fg_color = color_fila)
            fila_frame.grid(row = i, column = 0, sticky = "ew", columnspan = len(self.columnas), padx = 6, pady = 2)
            for col, texto_col in enumerate(self.columnas):
                minsize = ANCHO_COLUMNAS.get(texto_col, 100)
                fila_frame.grid_columnconfigure(col, weight = 1, minsize = minsize)
            fila_frame.bind("<Button-1>", lambda _e, aid = alumno.id: self._seleccionar_alumno(aid))

            proximo_pago = alumno_repo.calcular_proximo_pago(alumno.fecha_alta)
            datos = [
                alumno.nombre,
                alumno.apellidos,
                alumno.telefono,
                alumno.modalidad,
                alumno.frecuencia,
                self._formatear_moneda_eur(alumno.cuota),
                proximo_pago if proximo_pago else "-",
                "Activo" if alumno.activo else "Inactivo"
            ]

            for j, dato in enumerate(datos):
                lbl = ctk.CTkLabel(
                    fila_frame,
                    text = dato,
                    font = ctk.CTkFont(size = 12),
                    text_color = "#E4E7EB",
                    anchor = "w"
                )
                lbl.grid(row = 0, column = j, padx = 8, pady = 12, sticky = "ew")
                lbl.bind("<Button-1>", lambda _e, aid = alumno.id: self._seleccionar_alumno(aid))

    def _seleccionar_alumno(self, alumno_id):
        self.alumno_seleccionado_id = alumno_id
        self.cargar_alumnos(self.alumnos_visibles)

    def _obtener_alumno_seleccionado(self):
        if self.alumno_seleccionado_id is None:
            return None
        return alumno_repo.obtener_por_id(self.conn, self.alumno_seleccionado_id)

    def _abrir_modal_nuevo_alumno(self):
        self._abrir_modal_alumno(alumno = None)

    def _editar_alumno_seleccionado(self):
        alumno = self._obtener_alumno_seleccionado()
        if alumno is None:
            messagebox.showwarning("Editar alumno", "Selecciona un alumno para editar.")
            return
        self._abrir_modal_alumno(alumno = alumno)

    def _dar_baja_alumno_seleccionado(self):
        alumno = self._obtener_alumno_seleccionado()
        if alumno is None:
            messagebox.showwarning("Desactivar alumno", "Selecciona un alumno para desactivar.")
            return

        if not alumno.activo:
            messagebox.showinfo("Desactivar alumno", "El alumno ya está en estado inactivo.")
            return

        confirmar = messagebox.askyesno(
            "Confirmar desactivación",
            f"¿Desactivar a {alumno.nombre} {alumno.apellidos}?\nEsta acción no elimina el historial.",
        )
        if not confirmar:
            return

        ok = alumno_repo.dar_de_baja(self.conn, alumno.id)
        if ok:
            self.alumno_seleccionado_id = None
            self._aplicar_filtros()
            messagebox.showinfo("Desactivar alumno", "Alumno desactivado correctamente.")
        else:
            messagebox.showerror("Desactivar alumno", "No se pudo desactivar al alumno.")

    def _reactivar_alumno_seleccionado(self):
        alumno = self._obtener_alumno_seleccionado()
        if alumno is None:
            messagebox.showwarning("Reactivar alumno", "Selecciona un alumno para reactivar.")
            return

        if alumno.activo:
            messagebox.showinfo("Reactivar alumno", "El alumno ya está en estado activo.")
            return

        confirmar = messagebox.askyesno(
            "Confirmar reactivación",
            f"¿Reactivar a {alumno.nombre} {alumno.apellidos}?",
        )
        if not confirmar:
            return

        ok = alumno_repo.reactivar(self.conn, alumno.id)
        if ok:
            self.alumno_seleccionado_id = None
            self._aplicar_filtros()
            messagebox.showinfo("Reactivar alumno", "Alumno reactivado correctamente.")
        else:
            messagebox.showerror("Reactivar alumno", "No se pudo reactivar al alumno.")

    def _abrir_modal_alumno(self, alumno = None):
        if self._modal_abierta is not None and self._modal_abierta.winfo_exists():
            self._modal_abierta.focus()
            return

        modal = ctk.CTkToplevel(self)
        self._modal_abierta = modal
        modal.title("Editar alumno" if alumno else "Nuevo alumno")
        modal.geometry("620x560")
        modal.resizable(False, False)
        modal.configure(fg_color = "#252932")
        modal.grab_set()
        date_entry_cls = _obtener_dateentry_cls()

        cont = ctk.CTkFrame(modal, fg_color = "#252932")
        cont.pack(fill = "both", expand = True, padx = 18, pady = 18)
        for col in (0, 1):
            cont.grid_columnconfigure(col, weight = 1)

        ctk.CTkLabel(cont, text = "Nombre", text_color = "#E4E7EB").grid(row = 0, column = 0, sticky = "w", pady = (0, 4))
        entry_nombre = ctk.CTkEntry(cont, border_color = "#2F3542", fg_color = "#1A1D23")
        entry_nombre.grid(row = 1, column = 0, sticky = "ew", padx = (0, 8), pady = (0, 10))

        ctk.CTkLabel(cont, text = "Apellidos", text_color = "#E4E7EB").grid(row = 0, column = 1, sticky = "w", pady = (0, 4))
        entry_apellidos = ctk.CTkEntry(cont, border_color = "#2F3542", fg_color = "#1A1D23")
        entry_apellidos.grid(row = 1, column = 1, sticky = "ew", padx = (8, 0), pady = (0, 10))

        ctk.CTkLabel(cont, text = "Teléfono", text_color = "#E4E7EB").grid(row = 2, column = 0, sticky = "w", pady = (0, 4))
        entry_telefono = ctk.CTkEntry(cont, border_color = "#2F3542", fg_color = "#1A1D23")
        entry_telefono.grid(row = 3, column = 0, sticky = "ew", padx = (0, 8), pady = (0, 10))

        ctk.CTkLabel(cont, text = "Email", text_color = "#E4E7EB").grid(row = 2, column = 1, sticky = "w", pady = (0, 4))
        entry_email = ctk.CTkEntry(cont, border_color = "#2F3542", fg_color = "#1A1D23")
        entry_email.grid(row = 3, column = 1, sticky = "ew", padx = (8, 0), pady = (0, 10))

        ctk.CTkLabel(cont, text = "Fecha alta", text_color = "#E4E7EB").grid(row = 4, column = 0, sticky = "w", pady = (0, 4))
        if date_entry_cls is not None:
            campo_fecha = date_entry_cls(cont, date_pattern = "yyyy-mm-dd")
            campo_fecha.grid(row = 5, column = 0, sticky = "ew", padx = (0, 8), pady = (0, 10))
        else:
            campo_fecha = ctk.CTkEntry(cont, placeholder_text = "YYYY-MM-DD", border_color = "#2F3542", fg_color = "#1A1D23")
            campo_fecha.grid(row = 5, column = 0, sticky = "ew", padx = (0, 8), pady = (0, 10))

        modalidades = ["Boxeo", "K1", "MMA", "Grappling", "Cardio Fight", "BJJ", "Otro"]
        ctk.CTkLabel(cont, text = "Modalidad", text_color = "#E4E7EB").grid(row = 4, column = 1, sticky = "w", pady = (0, 4))
        combo_modalidad = ctk.CTkComboBox(
            cont, 
            values = modalidades, 
            border_color = "#2F3542",
            fg_color = "#1A1D23",
            button_color = "#EF4444",
            button_hover_color = "#DC2626"
        )
        combo_modalidad.grid(row = 5, column = 1, sticky = "ew", padx = (8, 0), pady = (0, 10))
        combo_modalidad.set(modalidades[0])

        ctk.CTkLabel(cont, text = "Frecuencia", text_color = "#E4E7EB").grid(row = 6, column = 0, sticky = "w", pady = (0, 4))
        entry_frecuencia = ctk.CTkEntry(
            cont,
            placeholder_text = "Ej: Mensual, Quincenal, 2x por semana, etc.",
            border_color = "#2F3542",
            fg_color = "#1A1D23"
        )
        entry_frecuencia.grid(row = 7, column = 0, sticky = "ew", padx = (0, 8), pady = (0, 10))

        ctk.CTkLabel(cont, text = "Cuota", text_color = "#E4E7EB").grid(row = 6, column = 1, sticky = "w", pady = (0, 4))
        entry_cuota = ctk.CTkEntry(cont, placeholder_text = "0.00", border_color = "#2F3542", fg_color = "#1A1D23")
        entry_cuota.grid(row = 7, column = 1, sticky = "ew", padx = (8, 0), pady = (0, 10))

        ctk.CTkLabel(cont, text = "Forma de pago", text_color = "#E4E7EB").grid(row = 8, column = 0, sticky = "w", pady = (0, 4))
        combo_forma_pago = ctk.CTkComboBox(
            cont, 
            values = ["Efectivo", "Tarjeta", "Transferencia"], 
            state = "readonly",
            border_color = "#2F3542",
            fg_color = "#1A1D23",
            button_color = "#EF4444",
            button_hover_color = "#DC2626"
        )
        combo_forma_pago.grid(row = 9, column = 0, sticky = "ew", padx = (0, 8), pady = (0, 10))
        combo_forma_pago.set("Efectivo")

        ctk.CTkLabel(cont, text = "Notas", text_color = "#E4E7EB").grid(row = 8, column = 1, sticky = "w", pady = (0, 4))
        entry_notas = ctk.CTkEntry(cont, border_color = "#2F3542", fg_color = "#1A1D23")
        entry_notas.grid(row = 9, column = 1, sticky = "ew", padx = (8, 0), pady = (0, 10))

        def autocompletar_cuota(_valor = None):
            modalidad = combo_modalidad.get().strip()
            frecuencia = entry_frecuencia.get().strip()
            if not modalidad or not frecuencia or "/" in modalidad:
                return
            tarifa = servicio_repo.buscar_tarifa(self.conn, modalidad, frecuencia)
            if tarifa is not None:
                entry_cuota.delete(0, "end")
                entry_cuota.insert(0, f"{float(tarifa):.2f}")

        combo_modalidad.configure(command = autocompletar_cuota)
        entry_frecuencia.bind("<KeyRelease>", autocompletar_cuota)

        if alumno is not None:
            entry_nombre.insert(0, alumno.nombre or "")
            entry_apellidos.insert(0, alumno.apellidos or "")
            entry_telefono.insert(0, alumno.telefono or "")
            entry_email.insert(0, alumno.email or "")
            if date_entry_cls is not None:
                try:
                    campo_fecha.set_date(alumno.fecha_alta)
                except Exception:
                    pass
            else:
                campo_fecha.insert(0, alumno.fecha_alta or "")

            if alumno.modalidad:
                combo_modalidad.set(alumno.modalidad)
            if alumno.frecuencia:
                entry_frecuencia.insert(0, alumno.frecuencia)
            entry_cuota.insert(0, f"{float(alumno.cuota):.2f}")
            combo_forma_pago.set(alumno.forma_pago or "Efectivo")
            entry_notas.insert(0, alumno.notas or "")
        else:
            autocompletar_cuota()

        def guardar():
            nombre = entry_nombre.get().strip()
            apellidos = entry_apellidos.get().strip()
            telefono = entry_telefono.get().strip()
            email = entry_email.get().strip()
            if date_entry_cls is not None:
                fecha_alta = campo_fecha.get_date().strftime("%Y-%m-%d")
            else:
                fecha_alta = campo_fecha.get().strip()
            modalidad = combo_modalidad.get().strip()
            frecuencia = entry_frecuencia.get().strip()
            forma_pago = combo_forma_pago.get().strip() or "Efectivo"
            notas = entry_notas.get().strip()

            if not nombre or not apellidos:
                messagebox.showerror("Alumno", "Nombre y apellidos son obligatorios.")
                return

            try:
                cuota = float(entry_cuota.get().replace(",", ".").strip())
            except Exception:
                messagebox.showerror("Alumno", "La cuota debe ser numérica.")
                return

            if alumno is None:
                nuevo = Alumno(
                    None,
                    nombre,
                    apellidos,
                    telefono,
                    email,
                    fecha_alta,
                    modalidad,
                    frecuencia,
                    forma_pago,
                    cuota,
                    1,
                    notas,
                )
                creado_id = alumno_repo.crear(self.conn, nuevo)
                ok = creado_id is not None
            else:
                editado = Alumno(
                    alumno.id,
                    nombre,
                    apellidos,
                    telefono,
                    email,
                    fecha_alta,
                    modalidad,
                    frecuencia,
                    forma_pago,
                    cuota,
                    alumno.activo,
                    notas,
                )
                ok = alumno_repo.actualizar(self.conn, editado)

            if not ok:
                messagebox.showerror("Alumno", "No se pudo guardar el alumno.")
                return

            modal.destroy()
            self._modal_abierta = None
            self._aplicar_filtros()

        def cerrar_modal():
            self._modal_abierta = None
            modal.destroy()

        frame_acciones = ctk.CTkFrame(cont, fg_color = "#252932")
        frame_acciones.grid(row = 10, column = 0, columnspan = 2, sticky = "ew", pady = (8, 0))
        frame_acciones.grid_columnconfigure(0, weight = 1)

        btn_cancelar = ctk.CTkButton(
            frame_acciones,
            text = "Cancelar",
            fg_color = "#4B5563",
            hover_color = "#374151",
            width = 120,
            font = ctk.CTkFont(size = 14),
            command = cerrar_modal,
        )
        btn_cancelar.grid(row = 0, column = 0, sticky = "w", padx = (0, 8), pady = 8)

        btn_guardar = ctk.CTkButton(
            frame_acciones,
            text = "Guardar",
            fg_color = "#10B981",
            hover_color = "#059669",
            width = 120,
            font = ctk.CTkFont(size = 14, weight = "bold"),
            command = guardar,
        )
        btn_guardar.grid(row = 0, column = 1, sticky = "e", pady = 8)

        modal.protocol("WM_DELETE_WINDOW", cerrar_modal)