import customtkinter as ctk
from PIL import Image
import os
import sys
import ventanas.dashboard_tab as dashboard_tab
import ventanas.alumnos_tab as alumnos_tab
import ventanas.productos_tab as productos_tab
import ventanas.finanzas_tab as finanzas_tab


class VentanaPrincipal:
    def __init__(self, conn):
        self.conn = conn

        ctk.set_appearance_mode("dark")
        self.ventana = ctk.CTk()
        self.ventana.title("Spartan Team - Gestión de Servicios y Productos")
        self.ventana.geometry("1200x700")
        self.ventana.minsize(1000, 620)

        self.botones_navegacion = {}
        self.paneles_secciones = {}
        self.boton_activo = None

        self.crear_interfaz()

    def crear_interfaz(self):
        # Grid principal de la ventana
        self.ventana.grid_rowconfigure(0, weight = 1)
        self.ventana.grid_columnconfigure(0, weight = 0)  # Sidebar
        self.ventana.grid_columnconfigure(1, weight = 1)  # Contenido

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(
            self.ventana, fg_color = "#13151A", corner_radius = 0, width = 240
        )
        self.sidebar_frame.grid(row = 0, column = 0, sticky = "nsew")
        self.sidebar_frame.grid_propagate(False)
        self.sidebar_frame.grid_columnconfigure(0, weight = 1)

        # Área principal
        self.main_frame = ctk.CTkFrame(
            self.ventana, fg_color = "#1A1D23", corner_radius = 0
        )
        self.main_frame.grid(row = 0, column = 1, sticky = "nsew")
        self.main_frame.grid_rowconfigure(0, weight = 1)
        self.main_frame.grid_columnconfigure(0, weight = 1)

        self._crear_sidebar()
        self._crear_paneles()
        self.mostrar_seccion("Dashboard")

    def _get_logo_path(self):
        logo_filename = "Logo.png"

        # Desarrollo: raíz del proyecto/recursos
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        dev_path = os.path.join(project_root, "recursos", logo_filename)
        if os.path.exists(dev_path):
            return dev_path

        if getattr(sys, "frozen", False):
            # 1) Priorizar carpeta externa junto al .exe
            exe_dir = os.path.dirname(sys.executable)
            external_path = os.path.join(exe_dir, "recursos", logo_filename)
            if os.path.exists(external_path):
                return external_path

            # 2) Fallback al recurso empaquetado
            base_path = getattr(sys, "_MEIPASS", "")
            pyinstaller_path = os.path.join(base_path, "recursos", logo_filename)
            if os.path.exists(pyinstaller_path):
                return pyinstaller_path

        return None

    def _crear_sidebar(self):

        logo_path = self._get_logo_path()

        if logo_path:
            imagen = Image.open(logo_path)
            self.logo = ctk.CTkImage(light_image = imagen, dark_image = imagen, size = (160, 160))
            etiqueta_logo = ctk.CTkLabel(self.sidebar_frame, text = "", image = self.logo)
            etiqueta_logo.grid(row = 0, column = 0, padx = 20, pady = (25, 10))
        else:
            etiqueta_logo = ctk.CTkLabel(self.sidebar_frame,
            text = "Spartan Team", font = ctk.CTkFont(size = 22, weight = "bold"), text_color = "white")
            etiqueta_logo.grid(row = 0, column = 0, padx = 20, pady = (25, 10))

        secciones = ["Dashboard", "Alumnos", "Finanzas", "Productos"]

        for i, nombre in enumerate(secciones, start = 1):
            boton = ctk.CTkButton(
                self.sidebar_frame,
                text = nombre,
                fg_color = "transparent",
                hover_color = "#2A2E38",
                text_color = "#E4E7EB",
                anchor = "w",
                corner_radius = 8,
                font = ctk.CTkFont(size = 14),
                command = lambda n = nombre: self.mostrar_seccion(n),
            )
            boton.grid(row = i, column = 0, padx = 16, pady = 8, sticky = "ew")
            self.botones_navegacion[nombre] = boton

        self.sidebar_frame.grid_rowconfigure(len(secciones) + 1, weight = 1)

    def _crear_paneles(self):

        crear_panel_dashboard = dashboard_tab.DashboardTab(self.main_frame, self.conn, on_data_changed = self._on_data_changed)
        crear_panel_dashboard.grid(row = 0, column = 0, sticky = "nsew")
        self.paneles_secciones["Dashboard"] = crear_panel_dashboard

        crear_panel_alumnos = alumnos_tab.AlumnosTab(self.main_frame, self.conn)
        crear_panel_alumnos.grid(row = 0, column = 0, sticky = "nsew")
        self.paneles_secciones["Alumnos"] = crear_panel_alumnos

        crear_panel_productos = productos_tab.ProductosTab(self.main_frame, self.conn, on_data_changed = self._on_data_changed)
        crear_panel_productos.grid(row = 0, column = 0, sticky = "nsew")
        self.paneles_secciones["Productos"] = crear_panel_productos

        crear_panel_finanzas = finanzas_tab.FinanzasTab(self.main_frame, self.conn)
        crear_panel_finanzas.grid(row = 0, column = 0, sticky = "nsew")
        self.paneles_secciones["Finanzas"] = crear_panel_finanzas

    def mostrar_seccion(self, nombre):
        if nombre not in self.paneles_secciones:
            return

        self._ocultar_todas_las_secciones()
        self._refrescar_seccion(nombre)
        self._mostrar_seccion(nombre)
        self._actualizar_boton_activo(nombre)

    def _refrescar_seccion(self, nombre):
        panel = self.paneles_secciones.get(nombre)
        if panel is not None and hasattr(panel, "refrescar"):
            panel.refrescar()

    def _on_data_changed(self, origen):
        # Refresca paneles dependientes cuando cambia la data de pagos/gastos.
        if origen == "dashboard":
            self._refrescar_seccion("Finanzas")
        if origen == "productos":
            self._refrescar_seccion("Finanzas")
            self._refrescar_seccion("Dashboard")
        self._refrescar_seccion("Dashboard")

    def _ocultar_todas_las_secciones(self):
        for panel in self.paneles_secciones.values():
            panel.grid_remove()

    def _mostrar_seccion(self, nombre):
        self.paneles_secciones[nombre].grid()

    def _actualizar_boton_activo(self, nombre):
        if self.boton_activo is not None:
            self.boton_activo.configure(fg_color = "transparent", text_color = "#E4E7EB")

        boton = self.botones_navegacion[nombre]
        boton.configure(fg_color = "#EF4444", text_color = "#FFFFFF")
        self.boton_activo = boton