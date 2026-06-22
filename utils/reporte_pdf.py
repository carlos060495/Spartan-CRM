import io
import os
import sys
from datetime import datetime
from collections import defaultdict
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from repositories import pago_repo, gasto_repo, producto_repo, alumno_repo


def _obtener_ruta_logo():
    """Detecta ruta del logo en desarrollo o en PyInstaller."""
    logo_filename = 'Logo.png'

    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    dev_path = os.path.join(project_root, 'recursos', logo_filename)
    if os.path.exists(dev_path):
        return dev_path

    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        external_path = os.path.join(exe_dir, 'recursos', logo_filename)
        if os.path.exists(external_path):
            return external_path

        meipass_dir = getattr(sys, '_MEIPASS', '')
        bundled_path = os.path.join(meipass_dir, 'recursos', logo_filename)
        if os.path.exists(bundled_path):
            return bundled_path

    return None


def _generar_grafico_barras(conn, mes_inicio, mes_fin):
    """
    Genera gráfico de barras: Ingresos vs Gastos por mes.
    Retorna BytesIO con imagen PNG embebida.
    """
    meses = []
    ingresos_list = []
    gastos_list = []
    
    # Generar lista de meses en rango
    desde = datetime.strptime(mes_inicio, "%Y-%m")
    hasta = datetime.strptime(mes_fin, "%Y-%m")
    
    actual = desde
    while actual <= hasta:
        mes_str = actual.strftime("%Y-%m")
        meses.append(mes_str)
        
        pagos_total = pago_repo.total_mes(conn, mes_str)
        ventas_total = producto_repo.total_ventas_mes(conn, mes_str)
        ingresos_list.append(pagos_total + ventas_total)
        
        gastos_total = gasto_repo.total_mes(conn, mes_str)
        gastos_list.append(gastos_total)
        
        # Avanzar un mes
        if actual.month == 12:
            actual = actual.replace(year = actual.year + 1, month = 1)
        else:
            actual = actual.replace(month = actual.month + 1)
    
    # Crear gráfico con Matplotlib
    fig, ax = plt.subplots(figsize = (8, 4))
    x_pos = range(len(meses))
    ancho = 0.35
    
    barras_ingresos = ax.bar([i - ancho / 2 for i in x_pos], ingresos_list, ancho, label = 'Ingresos', color = '#34D399')
    barras_gastos = ax.bar([i + ancho / 2 for i in x_pos], gastos_list, ancho, label = 'Gastos', color = '#F87171')
    
    ax.set_xlabel('Mes', fontsize = 10, color = '#E4E7EB')
    ax.set_ylabel('€', fontsize = 10, color = '#E4E7EB')
    ax.set_title('Ingresos vs Gastos', fontsize = 12, color = '#E4E7EB', weight = 'bold')
    ax.set_xticks(x_pos)
    ax.set_xticklabels(meses, fontsize = 8, color = '#9CA3AF')
    ax.legend(loc = 'upper left', fontsize = 9)
    ax.set_facecolor('#1A1A1A')
    fig.patch.set_facecolor('#0D0D0D')
    ax.tick_params(colors = '#9CA3AF')
    ax.spines['bottom'].set_color('#9CA3AF')
    ax.spines['left'].set_color('#9CA3AF')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Convertir a BytesIO
    img_buffer = io.BytesIO()
    plt.tight_layout()
    plt.savefig(img_buffer, format = 'png', facecolor = '#0D0D0D', bbox_inches = 'tight', dpi = 72)
    plt.close(fig)
    img_buffer.seek(0)
    return img_buffer


def _generar_grafico_pastel(conn):
    """
    Genera gráfico de pastel: Alumnos activos por modalidad.
    Retorna BytesIO con imagen PNG embebida.
    """
    alumnos = alumno_repo.obtener_todos(conn)
    modalidades_count = defaultdict(int)
    
    for alumno in alumnos:
        modalidad = alumno.modalidad if alumno.modalidad else "Sin modalidad"
        modalidades_count[modalidad] += 1
    
    if not modalidades_count:
        return None
    
    fig, ax = plt.subplots(figsize = (6, 4))
    etiquetas = list(modalidades_count.keys())
    valores = list(modalidades_count.values())
    colores = ['#C0392B', '#34D399', '#3B82F6', '#F59E0B', '#8B5CF6', '#EC4899', '#06B6D4', '#14B8A6']
    
    cuñas, textos, autotextos = ax.pie(valores, labels = etiquetas, autopct = '%1.1f%%', colors = colores, startangle = 90)
    
    for autotext in autotextos:
        autotext.set_color('#FFFFFF')
        autotext.set_fontsize(9)
        autotext.set_weight('bold')
    
    for text in textos:
        text.set_fontsize(10)
        text.set_color('#E4E7EB')
    
    ax.set_title('Alumnos por Modalidad', fontsize = 12, color = '#E4E7EB', weight = 'bold', pad = 20)
    fig.patch.set_facecolor('#0D0D0D')
    
    # Convertir a BytesIO
    img_buffer = io.BytesIO()
    plt.tight_layout()
    plt.savefig(img_buffer, format = 'png', facecolor = '#0D0D0D', bbox_inches = 'tight', dpi = 72)
    plt.close(fig)
    img_buffer.seek(0)
    return img_buffer


def generar_reporte(conn, mes_inicio, mes_fin):
    """
    Genera reporte PDF completo del período especificado.
    
    Parámetros:
    - conn: conexión SQLite
    - mes_inicio: formato YYYY-MM (ej: "2026-01")
    - mes_fin: formato YYYY-MM (ej: "2026-06")
    
    Retorna: ruta del archivo PDF generado.
    """
    # Crear documento PDF
    nombre_archivo = f"Reporte_Spartan_{mes_inicio}_a_{mes_fin}.pdf"
    ruta_pdf = os.path.join(os.path.expanduser("~"), "Desktop", nombre_archivo)
    
    doc = SimpleDocTemplate(ruta_pdf, pagesize = letter, topMargin = 0.5 * inch, bottomMargin = 0.5 * inch, leftMargin = 0.75 * inch, rightMargin = 0.75 * inch)
    story = []
    styles = getSampleStyleSheet()
    
    # Estilos personalizados
    titulo_style = ParagraphStyle(
        'CustomTitle',
        parent = styles['Heading1'],
        fontSize = 24,
        textColor = colors.HexColor('#C0392B'),
        spaceAfter = 6,
        alignment = TA_CENTER,
        fontName = 'Helvetica-Bold'
    )
    
    subtitulo_style = ParagraphStyle(
        'CustomSubtitle',
        parent = styles['Heading2'],
        fontSize = 12,
        textColor = colors.HexColor('#6B7280'),
        spaceAfter = 12,
        alignment = TA_CENTER,
        fontName = 'Helvetica'
    )
    
    seccion_style = ParagraphStyle(
        'SeccionStyle',
        parent = styles['Heading2'],
        fontSize = 14,
        textColor = colors.HexColor('#C0392B'),
        spaceAfter = 8,
        spaceBefore = 12,
        fontName = 'Helvetica-Bold'
    )
    
    # ========== SECCIÓN 1: CABECERA ==========
    logo_path = _obtener_ruta_logo()
    if logo_path:
        try:
            img_logo = Image(logo_path, width = 0.8 * inch, height = 0.8 * inch)
            story.append(img_logo)
            story.append(Spacer(1, 0.1 * inch))
        except:
            pass
    
    story.append(Paragraph("Spartan CRM", titulo_style))
    story.append(Paragraph(f"Período: {mes_inicio} a {mes_fin}", subtitulo_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # ========== SECCIÓN 2: RESUMEN ==========
    story.append(Paragraph("Resumen Financiero", seccion_style))
    
    # Calcular totales del período
    ingresos_total = 0.0
    gastos_total = 0.0
    
    desde = datetime.strptime(mes_inicio, "%Y-%m")
    hasta = datetime.strptime(mes_fin, "%Y-%m")
    
    actual = desde
    while actual <= hasta:
        mes_str = actual.strftime("%Y-%m")
        ingresos_total += pago_repo.total_mes(conn, mes_str) + producto_repo.total_ventas_mes(conn, mes_str)
        gastos_total += gasto_repo.total_mes(conn, mes_str)
        
        if actual.month == 12:
            actual = actual.replace(year = actual.year + 1, month = 1)
        else:
            actual = actual.replace(month = actual.month + 1)
    
    balance = ingresos_total - gastos_total
    
    datos_resumen = [
        ['Concepto', 'Monto'],
        ['Ingresos Totales', f'€{ingresos_total:,.2f}'],
        ['Gastos Totales', f'€{gastos_total:,.2f}'],
        ['Balance', f'€{balance:,.2f}']
    ]
    
    tabla_resumen = Table(datos_resumen, colWidths = [3 * inch, 2 * inch])
    tabla_resumen.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#C0392B')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F3F4F6')),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E5E7EB')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')])
    ]))
    
    story.append(tabla_resumen)
    story.append(Spacer(1, 0.2 * inch))
    
    # ========== SECCIÓN 3: GRÁFICO BARRAS ==========
    story.append(Paragraph("Ingresos vs Gastos", seccion_style))
    try:
        img_barras = _generar_grafico_barras(conn, mes_inicio, mes_fin)
        img_obj = Image(img_barras, width = 5.5 * inch, height = 3 * inch)
        story.append(img_obj)
        story.append(Spacer(1, 0.2 * inch))
    except Exception as e:
        print(f"Error al generar gráfico de barras: {e}")
    
    # ========== SECCIÓN 4: GRÁFICO PASTEL ==========
    story.append(Paragraph("Distribución de Alumnos por Modalidad", seccion_style))
    try:
        img_pastel = _generar_grafico_pastel(conn)
        if img_pastel:
            img_obj = Image(img_pastel, width = 4 * inch, height = 3 * inch)
            story.append(img_obj)
            story.append(Spacer(1, 0.2 * inch))
    except Exception as e:
        print(f"Error al generar gráfico de pastel: {e}")
    
    story.append(PageBreak())
    
    # ========== SECCIÓN 5: TABLA PAGOS ==========
    story.append(Paragraph("Detalle de Pagos", seccion_style))
    
    datos_pagos = [['Fecha', 'Alumno', 'Importe', 'Concepto']]
    
    actual = desde
    while actual <= hasta:
        mes_str = actual.strftime("%Y-%m")
        pagos = pago_repo.obtener_por_mes(conn, mes_str)
        
        for pago in pagos:
            alumno = alumno_repo.obtener_por_id(conn, pago.alumno_id)
            nombre_alumno = f"{alumno.nombre} {alumno.apellidos}".strip() if alumno else f"ID {pago.alumno_id}"
            datos_pagos.append([
                pago.fecha,
                nombre_alumno,
                f'€{pago.importe:,.2f}',
                pago.concepto or ""
            ])
        
        if actual.month == 12:
            actual = actual.replace(year = actual.year + 1, month = 1)
        else:
            actual = actual.replace(month = actual.month + 1)
    
    if len(datos_pagos) > 1:
        tabla_pagos = Table(datos_pagos, colWidths = [1.2 * inch, 2.2 * inch, 1 * inch, 1.5 * inch])
        tabla_pagos.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#C0392B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F3F4F6')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E5E7EB')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')]),
            ('ALIGN', (2, 1), (2, -1), 'RIGHT')
        ]))
        story.append(tabla_pagos)
    else:
        story.append(Paragraph("No hay pagos en el período especificado.", styles['Normal']))
    
    story.append(Spacer(1, 0.2 * inch))
    
    # ========== SECCIÓN 6: TABLA GASTOS ==========
    story.append(Paragraph("Detalle de Gastos", seccion_style))
    
    datos_gastos = [['Fecha', 'Categoría', 'Descripción', 'Importe']]
    
    actual = desde
    while actual <= hasta:
        mes_str = actual.strftime("%Y-%m")
        gastos = gasto_repo.obtener_por_mes(conn, mes_str)
        
        for gasto in gastos:
            datos_gastos.append([
                gasto.fecha,
                gasto.categoria or "",
                gasto.descripcion or "",
                f'€{gasto.importe:,.2f}'
            ])
        
        if actual.month == 12:
            actual = actual.replace(year = actual.year + 1, month = 1)
        else:
            actual = actual.replace(month = actual.month + 1)
    
    if len(datos_gastos) > 1:
        tabla_gastos = Table(datos_gastos, colWidths = [1.2 * inch, 1.3 * inch, 2 * inch, 1.2 * inch])
        tabla_gastos.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#C0392B')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F3F4F6')),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E5E7EB')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')]),
            ('ALIGN', (3, 1), (3, -1), 'RIGHT')
        ]))
        story.append(tabla_gastos)
    else:
        story.append(Paragraph("No hay gastos en el período especificado.", styles['Normal']))
    
    # Generar PDF
    doc.build(story)
    
    return ruta_pdf
