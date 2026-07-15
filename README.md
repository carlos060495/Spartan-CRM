# Spartan CRM

Sistema de gestión CRM de escritorio para gimnasios y equipos deportivos. Permite administrar alumnos, pagos, gastos, productos y generar reportes financieros, todo desde una interfaz oscura moderna construida con Python y CustomTkinter.

---

## Características

- **Dashboard** — Vista general con métricas en tiempo real: alumnos activos, pagados el mes actual, en mora e ingresos del mes. Pago rápido directo desde la lista de morosos.
- **Alumnos** — Alta, baja y gestión completa de alumnos: modalidad, frecuencia, forma de pago, cuota, historial de pagos y asistencias.
- **Finanzas** — Registro y seguimiento de pagos e ingresos por mes, control de gastos por categoría y balance mensual.
- **Productos** — Catálogo de productos con stock, registro de ventas y control de inventario.
- **Reportes PDF** — Generación de reportes financieros por rango de meses con ReportLab.
- **Base de datos portátil** — SQLite embebida; compatible con ejecutable `.exe` generado con PyInstaller.

---

## Capturas de pantalla

> Añade aquí capturas de la aplicación (Dashboard, Alumnos, Finanzas, Productos).

---

## Requisitos

- Python 3.10 o superior
- Las dependencias listadas en `requirements.txt`

| Paquete | Versión mínima |
|---|---|
| customtkinter | 5.2.2 |
| Pillow | 11.0.0 |
| reportlab | 4.0.7 |
| matplotlib | 3.8.0 |
| tkcalendar | 1.6.1 |

---

## Instalación

```bash
# 1. Clona el repositorio
git clone https://github.com/carlos060495/Spartan-CRM.git
cd Spartan-CRM

# 2. Crea y activa un entorno virtual (recomendado)
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Instala las dependencias
pip install -r requirements.txt
```

---

## Uso

```bash
python main.py
```

Al arrancar por primera vez se crea automáticamente la base de datos `spartan_team.db` en la raíz del proyecto. Si ya dispones de una base de datos existente, la aplicación ofrece un diálogo para localizarla.

---

## Ejecutable (Windows)

En la carpeta `ejecutable/` se incluye `SpartanCRM.exe`, generado con PyInstaller. Para usarlo:

1. Copia `SpartanCRM.exe` a la carpeta deseada.
2. Asegúrate de que la carpeta `recursos/` (con `Logo.png`) esté en la misma ubicación que el ejecutable.
3. Ejecuta `SpartanCRM.exe`. La base de datos `spartan_team.db` se creará junto al ejecutable.

---

## Estructura del proyecto

```
Spartan-CRM/
├── main.py                  # Punto de entrada de la aplicación
├── requirements.txt         # Dependencias Python
├── recursos/
│   └── Logo.png             # Logo de la aplicación
├── ejecutable/
│   └── SpartanCRM.exe       # Ejecutable Windows (PyInstaller)
├── database/
│   ├── conection.py         # Inicialización y creación de tablas SQLite
│   └── database_manager.py  # Modelos de datos (dataclasses)
├── repositories/            # Capa de acceso a datos (un repo por entidad)
│   ├── alumno_repo.py
│   ├── pago_repo.py
│   ├── gasto_repo.py
│   ├── producto_repo.py
│   └── servicio_repo.py
├── ventanas/                # Vistas/pestañas de la interfaz gráfica
│   ├── ventana_main.py      # Ventana principal y barra lateral
│   ├── dashboard_tab.py     # Pestaña Dashboard
│   ├── alumnos_tab.py       # Pestaña Alumnos
│   ├── finanzas_tab.py      # Pestaña Finanzas
│   └── productos_tab.py     # Pestaña Productos
└── utils/
    └── reporte_pdf.py       # Generación de reportes PDF
```

---

## Base de datos

La aplicación utiliza **SQLite** con las siguientes tablas:

| Tabla | Descripción |
|---|---|
| `alumnos` | Datos personales y configuración de cuota de cada alumno |
| `pagos` | Registro de pagos mensuales por alumno |
| `gastos` | Gastos del negocio por categoría |
| `asistencias` | Control de asistencia por alumno |
| `servicios` | Catálogo de modalidades y precios |
| `productos` | Inventario de productos con stock |
| `ventas_productos` | Historial de ventas de productos |

---

## Licencia

Este proyecto no incluye una licencia explícita. Todos los derechos reservados al autor.
