import io
from datetime import date, datetime
from xml.sax.saxutils import escape

import streamlit as st
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def texto_seguro(valor):
    if valor is None:
        return ""
    return escape(str(valor)).replace("\n", "<br/>")


def formato_moneda(valor):
    return f"$ {valor:,.0f}".replace(",", ".")


def crear_factura_ropa_pdf(datos):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm,
    )

    estilos = getSampleStyleSheet()
    estilo_titulo = ParagraphStyle(
        "TituloFactura",
        parent=estilos["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4,
    )
    estilo_subtitulo = ParagraphStyle(
        "SubtituloFactura",
        parent=estilos["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#6B7280"),
        spaceAfter=12,
    )
    estilo_seccion = ParagraphStyle(
        "SeccionTabla",
        parent=estilos["Normal"],
        fontSize=10,
        textColor=colors.white,
    )
    estilo_normal = ParagraphStyle(
        "TextoNormal",
        parent=estilos["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#111827"),
    )
    estilo_centro = ParagraphStyle(
        "CeldaCentro",
        parent=estilo_normal,
        alignment=TA_CENTER,
    )
    estilo_derecha = ParagraphStyle(
        "CeldaDerecha",
        parent=estilo_normal,
        alignment=TA_RIGHT,
    )
    estilo_pie = ParagraphStyle(
        "PiePagina",
        parent=estilos["Normal"],
        fontSize=8.5,
        textColor=colors.HexColor("#6B7280"),
        alignment=TA_CENTER,
    )

    elementos = [
        Paragraph("FACTURA DE VENTA / COMPROBANTE", estilo_titulo),
        Paragraph(
            f"Generado el {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            estilo_subtitulo,
        ),
    ]

    tabla_info = Table(
        [
            [
                Paragraph("<b>INFORMACIÓN DE LA BOUTIQUE</b>", estilo_seccion),
                Paragraph("<b>DATOS DEL PEDIDO</b>", estilo_seccion),
            ],
            [
                Paragraph(
                    f"<b>Negocio:</b> {texto_seguro(datos['nombre_empresa'])}<br/>"
                    f"<b>NIT simulado:</b> {texto_seguro(datos['nit_empresa'])}<br/>"
                    f"<b>Teléfono:</b> {texto_seguro(datos['telefono_empresa'])}<br/>"
                    f"<b>Dirección:</b> {texto_seguro(datos['direccion_empresa'])}",
                    estilo_normal,
                ),
                Paragraph(
                    f"<b>Factura N.º:</b> {texto_seguro(datos['numero_factura'])}<br/>"
                    f"<b>Fecha:</b> {texto_seguro(datos['fecha_factura'])}<br/>"
                    f"<b>Método de pago:</b> {texto_seguro(datos['metodo_pago'])}<br/>"
                    f"<b>Vendedor(a):</b> {texto_seguro(datos['vendedor'])}",
                    estilo_normal,
                ),
            ],
        ],
        colWidths=[9.3 * cm, 9.3 * cm],
    )
    tabla_info.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111827")),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F9FAFB")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elementos.extend([tabla_info, Spacer(1, 12)])

    tabla_cliente = Table(
        [
            [Paragraph("<b>DATOS DEL CLIENTE</b>", estilo_seccion)],
            [
                Paragraph(
                    f"<b>Cliente:</b> {texto_seguro(datos['cliente_nombre'])} &nbsp;|&nbsp; "
                    f"<b>C.C. / NIT:</b> {texto_seguro(datos['cliente_documento'])}<br/>"
                    f"<b>Teléfono:</b> {texto_seguro(datos['cliente_telefono'])} &nbsp;|&nbsp; "
                    f"<b>Dirección:</b> {texto_seguro(datos['cliente_direccion'])}",
                    estilo_normal,
                )
            ],
        ],
        colWidths=[18.6 * cm],
    )
    tabla_cliente.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#374151")),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F9FAFB")),
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#D1D5DB")),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    elementos.extend([tabla_cliente, Spacer(1, 14)])

    filas = [
        [
            Paragraph("<b>Ref.</b>", estilo_seccion),
            Paragraph("<b>Prenda</b>", estilo_seccion),
            Paragraph("<b>Talla</b>", estilo_seccion),
            Paragraph("<b>Color</b>", estilo_seccion),
            Paragraph("<b>Cant.</b>", estilo_seccion),
            Paragraph("<b>V. Unit.</b>", estilo_seccion),
            Paragraph("<b>Subtotal</b>", estilo_seccion),
        ]
    ]
    for item in datos["items"]:
        sub = item["cantidad"] * item["precio_unitario"]
        filas.append(
            [
                Paragraph(texto_seguro(item["referencia"]), estilo_normal),
                Paragraph(texto_seguro(item["prenda"]), estilo_normal),
                Paragraph(texto_seguro(item["talla"]), estilo_centro),
                Paragraph(texto_seguro(item["color"]), estilo_centro),
                Paragraph(str(item["cantidad"]), estilo_centro),
                Paragraph(formato_moneda(item["precio_unitario"]), estilo_derecha),
                Paragraph(formato_moneda(sub), estilo_derecha),
            ]
        )

    tabla_prendas = Table(
        filas,
        colWidths=[2.0 * cm, 5.4 * cm, 1.6 * cm, 2.2 * cm, 1.4 * cm, 3.0 * cm, 3.0 * cm],
        repeatRows=1,
    )
    tabla_prendas.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#111827")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F4F6")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elementos.extend([tabla_prendas, Spacer(1, 12)])

    tabla_totales = Table(
        [
            ["", Paragraph("<b>Subtotal:</b>", estilo_derecha), Paragraph(formato_moneda(datos["subtotal"]), estilo_derecha)],
            ["", Paragraph(f"<b>Descuento ({datos['descuento_pct']}%):</b>", estilo_derecha), Paragraph(f"- {formato_moneda(datos['descuento_valor'])}", estilo_derecha)],
            ["", Paragraph(f"<b>IVA ({datos['iva_pct']}%):</b>", estilo_derecha), Paragraph(formato_moneda(datos["iva_valor"]), estilo_derecha)],
            ["", Paragraph("<b>TOTAL:</b>", estilo_derecha), Paragraph(f"<b>{formato_moneda(datos['total'])}</b>", estilo_derecha)],
        ],
        colWidths=[11.6 * cm, 4.0 * cm, 3.0 * cm],
    )
    tabla_totales.setStyle(
        TableStyle(
            [
                ("GRID", (1, 0), (-1, -1), 0.6, colors.HexColor("#D1D5DB")),
                ("BACKGROUND", (1, 3), (-1, 3), colors.HexColor("#E5E7EB")),
                ("TOPPADDING", (1, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (1, 0), (-1, -1), 6),
                ("LEFTPADDING", (1, 0), (-1, -1), 6),
                ("RIGHTPADDING", (1, 0), (-1, -1), 6),
            ]
        )
    )
    elementos.extend([tabla_totales, Spacer(1, 14)])

    if datos.get("observaciones"):
        elementos.extend(
            [
                Paragraph(
                    f"<b>Observaciones:</b> {texto_seguro(datos['observaciones'])}",
                    estilo_normal,
                ),
                Spacer(1, 12),
            ]
        )

    elementos.append(
        Paragraph("¡Gracias por su compra! Cambios hasta 15 días con factura y etiqueta.", estilo_pie)
    )

    doc.build(elementos)
    buffer.seek(0)
    return buffer.getvalue()


def main():
    st.set_page_config(page_title="Facturación Boutique", page_icon="🧥", layout="wide")
    st.title("🧥 Facturación de Ropa")

    if "prendas_factura" not in st.session_state:
        st.session_state.prendas_factura = [
            {
                "referencia": "CAM-01",
                "prenda": "Camiseta Oversize",
                "talla": "M",
                "color": "Negro",
                "cantidad": 1,
                "precio_unitario": 55000.0,
            }
        ]

    with st.sidebar:
        st.header("Boutique")
        nombre_empresa = st.text_input("Nombre", value="Moda Urbana")
        nit_empresa = st.text_input("NIT simulado", value="901.456.789-2")
        telefono_empresa = st.text_input("Teléfono", value="315 555 0199")
        direccion_empresa = st.text_input("Dirección", value="Calle Principal # 12-34")
        vendedor = st.text_input("Vendedor(a)", value="Asesor")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Pedido")
        numero_factura = st.text_input("N.º Factura", value="FAC-0001")
        fecha_factura = st.date_input("Fecha", value=date.today())
        metodo_pago = st.selectbox("Pago", ["Efectivo", "Transferencia", "Tarjeta"])

    with c2:
        st.subheader("Cliente")
        cliente_nombre = st.text_input("Nombre cliente", value="Cliente Mostrador")
        cliente_documento = st.text_input("Documento", value="222222222222")
        cliente_telefono = st.text_input("Teléfono cliente", value="300 000 0000")
        cliente_direccion = st.text_input("Dirección cliente", value="Ipiales")

    st.subheader("Agregar prenda")
    with st.form("form_prenda", clear_on_submit=True):
        f1, f2, f3, f4, f5, f6 = st.columns([1.2, 3, 1, 1.4, 1, 1.8])
        ref = f1.text_input("Ref.", placeholder="JEA-01")
        prenda = f2.text_input("Prenda", placeholder="Jean")
        talla = f3.selectbox("Talla", ["S", "M", "L", "XL", "Única"])
        color = f4.text_input("Color", placeholder="Azul")
        cant = f5.number_input("Cant.", min_value=1, value=1, step=1)
        precio = f6.number_input("Precio", min_value=0.0, value=70000.0, step=5000.0)
        if st.form_submit_button("Agregar"):
            if prenda.strip():
                st.session_state.prendas_factura.append(
                    {
                        "referencia": ref.strip() or "S/R",
                        "prenda": prenda.strip(),
                        "talla": talla,
                        "color": color.strip() or "N/A",
                        "cantidad": int(cant),
                        "precio_unitario": float(precio),
                    }
                )
                st.rerun()

    st.subheader("Prendas en factura")
    for i, it in enumerate(st.session_state.prendas_factura):
        r1, r2, r3, r4, r5 = st.columns([3.5, 1.5, 1, 2, 0.8])
        r1.write(f"**{it['prenda']}** ({it['referencia']})")
        r2.write(f"{it['talla']} / {it['color']}")
        r3.write(f"x{it['cantidad']}")
        r4.write(formato_moneda(it["cantidad"] * it["precio_unitario"]))
        if r5.button("X", key=f"rm_{i}"):
            st.session_state.prendas_factura.pop(i)
            st.rerun()

    obs = st.text_area("Observaciones", value="Sin cambios en promociones.")
    d1, d2 = st.columns(2)
    desc_pct = d1.number_input("Descuento (%)", min_value=0.0, max_value=100.0, value=0.0)
    iva_pct = d2.number_input("IVA (%)", min_value=0.0, max_value=50.0, value=0.0)

    subtotal = sum(x["cantidad"] * x["precio_unitario"] for x in st.session_state.prendas_factura)
    desc_val = subtotal * (desc_pct / 100.0)
    base = subtotal - desc_val
    iva_val = base * (iva_pct / 100.0)
    total = base + iva_val

    st.write(f"**Subtotal:** {formato_moneda(subtotal)} | **Total:** {formato_moneda(total)}")

    datos = {
        "nombre_empresa": nombre_empresa,
        "nit_empresa": nit_empresa,
        "telefono_empresa": telefono_empresa,
        "direccion_empresa": direccion_empresa,
        "vendedor": vendedor,
        "numero_factura": numero_factura,
        "fecha_factura": fecha_factura.strftime("%d/%m/%Y"),
        "metodo_pago": metodo_pago,
        "cliente_nombre": cliente_nombre,
        "cliente_documento": cliente_documento,
        "cliente_telefono": cliente_telefono,
        "cliente_direccion": cliente_direccion,
        "items": st.session_state.prendas_factura,
        "subtotal": subtotal,
        "descuento_pct": desc_pct,
        "descuento_valor": desc_val,
        "iva_pct": iva_pct,
        "iva_valor": iva_val,
        "total": total,
        "observaciones": obs,
    }

    pdf_data = crear_factura_ropa_pdf(datos)
    st.download_button(
        "Descargar PDF",
        data=pdf_data,
        file_name=f"{numero_factura.strip() or 'factura'}.pdf",
        mime="application/pdf",
    )


if __name__ == "__main__":
    main()