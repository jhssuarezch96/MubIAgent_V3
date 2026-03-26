import io
import copy
from datetime import datetime

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import cm
from quotation.incoterms import INCOTERMS
from PyPDF2 import PdfReader, PdfWriter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Frame



class PDFGenerator:

    def __init__(self, template_path="templates/cotizacion_template.pdf"):
        self.template_path = template_path


    def generate(self, client, items, country, incoterm, output_path="output/cotizacion.pdf"):

        packet = io.BytesIO()

        c = canvas.Canvas(packet, pagesize=letter)

        width, height = letter

        # =============================
        # MONEDA SEGÚN PAÍS
        # =============================

        currency_map = {
            "Colombia": "COP",
            "USA": "USD",
            "Mexico": "MXN",
            "Jordan": "USD"
        }

        currency = currency_map.get(country, "USD")

        # =============================
        # DATOS CLIENTE
        # =============================

        c.setFont("Helvetica",10)

        fecha = datetime.now().strftime("%d/%m/%Y")

        top_margin = height - (3 * cm)

        c.setFont("Helvetica-Bold",10)
        c.drawString(450, top_margin - 10, f"Fecha: {fecha}")

        c.setFont("Helvetica-Bold",10)
        c.drawString(60, top_margin - 10, f"Cliente: {client['name']}")

        c.setFont("Helvetica",10)
        c.drawString(60, top_margin - 25, f"Empresa: {client.get('company','')}")

        c.setFont("Helvetica-Bold",10)
        c.drawString(60, top_margin - 40, f"País: {country}")

               
        incoterm_text = INCOTERMS.get(incoterm, {}).get("description", incoterm)

        c.setFont("Helvetica-Bold",10)
        c.drawString(60, top_margin - 55, "Solicitud de información en una licitación:")

        styles = getSampleStyleSheet()
        from reportlab.lib.styles import ParagraphStyle

        terms_style = ParagraphStyle(
            "terms",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=12
        )

        incoterm_paragraph = Paragraph(
            incoterm_text,
            styles["Normal"]
        )

        incoterm_width = 450
        incoterm_height = 0

        w, incoterm_height = incoterm_paragraph.wrap(incoterm_width, height)

        incoterm_paragraph.drawOn(c, 60, top_margin - 60 - incoterm_height)

        # =============================
        # TABLA PRODUCTOS
        # =============================

        styles = getSampleStyleSheet()

        table_data = [
            ["Ítem", "Código", "Descripción", "Cantidad", "Costo Und.", "% Desc", "Costo Total"]
        ]

        subtotal = 0
        total_general = 0

        for i, item in enumerate(items, start=1):

            cantidad = item.get("cantidad", 1)
            precio = item.get("precio_unitario", 0)
            precio_desc = item.get("precio_descuento", precio)

            descuento = 0
            if precio != 0:
                descuento = round((1 - precio_desc / precio) * 100)

            total = precio_desc * cantidad

            subtotal += precio * cantidad
            total_general += total

            descripcion = Paragraph(
                item.get("descripcion", "Sin descripción"),
                styles["Normal"]
            )

            code = item.get("codigo","")
            url = item.get("url","")

            if url:
                codigo_cell = Paragraph(
                    f'<link href="{url}"><font color="blue"><u>{code}</u></font></link>',
                    styles["Normal"]
                )
            else:
                codigo_cell = Paragraph(code, styles["Normal"])

            table_data.append([
                i,
                codigo_cell,
                descripcion,
                cantidad,
                f"{currency} {precio:,.0f}",
                f"{descuento}%",
                f"{currency} {total:,.0f}"
            ])

        # =============================
        # CREAR TABLA
        # =============================

        table = Table(
            table_data,
            colWidths=[40,60,170,70,70,60,70]
        )

        table.setStyle(TableStyle([

            ("BACKGROUND",(0,0),(-1,0),colors.lightgrey),

            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

            ("FONTSIZE",(0,0),(-1,-1),9),

            ("ALIGN",(0,0),(0,-1),"CENTER"),
            ("ALIGN",(3,1),(-1,-1),"CENTER"),

            ("VALIGN",(0,0),(-1,-1),"MIDDLE"),

            ("GRID",(0,0),(-1,-1),0.5,colors.grey)

        ]))

        # =============================
        # POSICIÓN TABLA
        # 6 cm desde arriba
        # =============================

        table.wrapOn(c, width, height)

        y_position = top_margin - 90 - incoterm_height

        w, h = table.wrap(width, height)
        table.drawOn(c, 40, y_position - h)

        table_bottom = y_position - h

        # =============================
        # TOTALES
        # =============================

        descuento_total = subtotal - total_general

        bottom_margin = 3 * cm

        totals_y = table_bottom - 15

        c.setFont("Helvetica-Bold", 9)

        c.drawString(380, totals_y, "SUBTOTAL:")
        c.drawString(470, totals_y, f"{currency} {subtotal:,.0f}")

        c.drawString(380, totals_y - 15, "DESCUENTO:")
        c.drawString(470, totals_y - 15, f"{currency} {descuento_total:,.0f}")

        c.drawString(380, totals_y - 30, "TOTAL:")
        c.drawString(470, totals_y - 30, f"{currency} {total_general:,.0f}")

        # =============================
        # SECCIÓN FINAL DE COTIZACIÓN
        # =============================
        
        style_terms = ParagraphStyle(
            "terms",
            fontName="Helvetica",
            fontSize=9,
            leading=13
        )

        story = [
            Paragraph("<b>1. Validez de la oferta:</b> 120 días naturales a partir de la fecha de este documento.", style_terms),

            Paragraph("<b>2. Garantía general:</b>", style_terms),
            Paragraph("- Un (1) año para la estructura contra defectos de fabricación.", style_terms),
            Paragraph("- Un (1) año para la tapicería contra defectos de fabricación.", style_terms),
            Paragraph(
                "Nota: No se cubren los daños resultantes de un uso inadecuado, el incumplimiento de los procedimientos "
                "de limpieza o la falta de mantenimiento preventivo según lo recomendado en los manuales de Mubimedical.",
                style_terms
            ),

            Paragraph("<b>3. No incluido:</b>", style_terms),
            Paragraph("a. Entrega en Jordania. Se puede incluir si se requiere, con un coste adicional.", style_terms),
            Paragraph("b. Mantenimiento preventivo. Se puede incluir si se requiere, con un coste adicional.", style_terms),

            Paragraph("<b>4. Incluido:</b>", style_terms),
            Paragraph(
                "a. Dos (2) sesiones de formación en Colombia para el equipo de asistencia técnica "
                "(2 personas x 3 días), con alojamiento y comidas a cargo de Mubimedical.",
                style_terms
            ),
            Paragraph("b. Kit de consumibles según lo determine el fabricante.", style_terms),
            Paragraph("c. Manuales de mantenimiento y de usuario.", style_terms),
            Paragraph("d. Guía rápida para el paciente sobre la silla con código QR.", style_terms),
            Paragraph("e. Certificado de origen para fines de importación.", style_terms),

            Paragraph("<b>5. Plazo de fabricación:</b> 60 días a partir de la recepción de la orden de compra.", style_terms),

            Paragraph("<b>6. Adjuntamos</b> las fichas técnicas de los productos propuestos para su revisión.", style_terms),

            Paragraph("Gracias.", style_terms),

            Paragraph("Atentamente,", style_terms),
            Paragraph("Wilmar Ortiz Cárdenas", style_terms),

            Paragraph(
                '<link href="mailto:Gerencia@mubimedical.com"><u>Gerencia@mubimedical.com</u></link>',
                style_terms
            ),

            Paragraph(
                '<link href="tel:+573174238419"><u>+573174238419</u></link>',
                style_terms
            ),

            Paragraph("Gerente de Unidad de Negocio", style_terms),

            Paragraph(
                '<link href="https://www.mubimedical.com"><u>www.mubimedical.com</u></link>',
                style_terms
            )
        ]

        terms_y = totals_y - 50
        bottom_limit = 3 * cm

        frame = Frame(
            40,
            bottom_limit,
            width - 80,
            terms_y - bottom_limit,
            showBoundary=0
        )

        frame.addFromList(story, c)

        while story:
            c.showPage()

            frame = Frame(
                40,
                bottom_limit,
                width - 80,
                height - (3 * cm) - bottom_limit,
                showBoundary=0
            )

            frame.addFromList(story, c)

        
        c.save()

        packet.seek(0)

        # =============================
        # CARGAR TEMPLATE
        # =============================

        template = PdfReader(self.template_path)
        overlay = PdfReader(packet)

        writer = PdfWriter()

        for i in range(len(overlay.pages)):

            # volver a leer el template para evitar conflictos internos
            template_page = PdfReader(self.template_path).pages[0]

            # fusionar contenido dinámico
            template_page.merge_page(overlay.pages[i])

            writer.add_page(template_page)
            
            
        # =============================
        # GUARDAR PDF
        # =============================

        with open(output_path, "wb") as output_file:
            writer.write(output_file)

        return output_path