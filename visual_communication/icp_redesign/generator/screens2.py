"""Screens 03–05 (+ 04b alternative state) and the design-system sheet."""
import os

from svgkit import SVG, C, W, MARGIN, span, colx, tw, ICONS
from components import (HEADER_H, STEPPER_H, FOOTER_H, button, link, chip, checkbox, radio, field, header,
                        stepper, breadcrumb, footer, card, icon_tile, section_title, summary_card, logo)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "svg")
P = {}
TRAMITE = "Toma de huella · Expedición de TIE"
TRAMITE_CORTO = "Toma de huella (TIE)"


def frame(height, title):
    s = SVG(W, height, title)
    s.rect(0, 0, W, height, fill=C["bg"], gid="frame-bg")
    return s


def finish(s, name):
    s.save(os.path.join(OUT, name))
    P[name] = s.problems


def page_title(s, y, title, sub=None):
    with s.g("titulo-pagina"):
        s.text(MARGIN, y + 34, title, 32, 700)
        if sub:
            s.text(MARGIN, y + 68, sub, 16, 400, C["text2"])


# =========================================================================== 03 DATOS
def screen_datos():
    H = 1500
    s = frame(H, "03 Tus datos – formulario")
    header(s, active="Pedir cita")
    stepper(s, 2)
    y0 = HEADER_H + STEPPER_H
    with s.g("link/volver-tramites"):
        s.icon("arrow-left", MARGIN, y0 + 31, 18, C["primary"])
        s.text_mid(MARGIN + 26, y0 + 40, "Volver a trámites", 15, 600, C["primary"])
    page_title(s, y0 + 64, "Tus datos", "Los usamos solo para identificarte y enviarte el justificante de la cita.")
    y = y0 + 164
    fw = span(8)
    with s.g("formulario"):
        card(s, MARGIN, y, fw, 780, "formulario")
        px = MARGIN + 32
        iw = fw - 64
        # --- document
        with s.g("seccion/documento"):
            s.text(px, y + 46, "Documento de identidad", 20, 600)
            s.text(px, y + 76, "Tipo de documento", 14, 500)
            with s.g("control-segmentado/tipo-documento"):
                sw_ = iw / 3
                s.rect(px, y + 90, iw, 48, fill=C["bg"], stroke=C["border"], r=8)
                for i, lab in enumerate(["NIE", "Pasaporte", "DNI"]):
                    with s.g("segmento/" + lab.lower()):
                        if i == 0:
                            s.rect(px + 4, y + 94, sw_ - 8, 40, fill=C["white"], stroke=C["primary"], r=6, sw=1.5)
                            s.icon("check", px + sw_ / 2 - tw(lab, 15, 600) / 2 - 24, y + 104, 18, C["primary"], 2.5)
                        s.text_center(px + i * sw_ + sw_ / 2 + (6 if i == 0 else 0), y + 114, lab, 15,
                                      600 if i == 0 else 500, C["primary"] if i == 0 else C["text2"])
            field(s, px, y + 160, (iw - 24) / 2, "Número de NIE", value="Y1234567X", state="success",
                  helper="Formato correcto", gid="input/numero-nie", required=True)
            with s.g("ayuda-formato"):
                hx = px + (iw - 24) / 2 + 24
                s.rect(hx, y + 188, (iw - 24) / 2, 76, fill=C["primary_50"], r=8)
                s.icon("idcard", hx + 16, y + 202, 22, C["primary"])
                s.text(hx + 48, y + 216, "Letra + 7 números + letra", 14, 600, C["primary"])
                s.text(hx + 48, y + 240, "Ejemplo: X1234567L", 14, 400, C["text2"])
        s.line(px, y + 300, px + iw, y + 300, C["border_subtle"])
        # --- personal
        with s.g("seccion/datos-personales"):
            s.text(px, y + 344, "Datos personales", 20, 600)
            field(s, px, y + 364, iw, "Nombre y apellidos", value="Amina Haddad", gid="input/nombre", required=True)
            half = (iw - 24) / 2
            field(s, px, y + 456, half, "Año de nacimiento", value="1994", gid="input/ano-nacimiento", required=True)
            field(s, px + half + 24, y + 456, half, "País de nacionalidad", value="Marruecos", select=True,
                  gid="input/pais-nacionalidad", required=True)
        s.line(px, y + 556, px + iw, y + 556, C["border_subtle"])
        # --- contact
        with s.g("seccion/contacto"):
            s.text(px, y + 600, "Contacto para el justificante", 20, 600)
            field(s, px, y + 620, half, "Teléfono móvil", value="+34 612 345 678", icon="phone", gid="input/telefono")
            field(s, px + half + 24, y + 620, half, "Correo electrónico", value="amina.haddad@gmail", icon="mail",
                  state="error", helper="Falta el dominio. Ejemplo: nombre@gmail.com", gid="input/correo")
    with s.g("acciones"):
        ay = y + 780 + 32
        button(s, MARGIN, ay, "Volver", "secondary", w=160, icon="arrow-left", gid="btn/volver")
        button(s, MARGIN + fw - 220, ay, "Continuar", "primary", w=220, icon_right="arrow-right", gid="btn/continuar")
        s.text(MARGIN + 184, ay + 30, "Los campos con * son obligatorios", 14, 400, C["text3"])
    # --- side summary
    sx = colx(8) + 0
    summary_card(s, sx, y, span(4), [
        ("pin", "Provincia", "Barcelona", "Cambiar"),
        ("fingerprint", "Trámite", TRAMITE_CORTO, "Cambiar"),
    ], gid="card/resumen")
    with s.g("card/privacidad"):
        py = y + 24 + 44 + 2 * 72 + 16 + 24
        card(s, sx, py, span(4), 120, "card/privacidad")
        s.icon("shield", sx + 24, py + 24, 24, C["success"])
        s.text(sx + 60, py + 42, "Tus datos están protegidos", 16, 600)
        s.wrap(sx + 60, py + 54, "Solo se usan para gestionar esta cita. Puedes anularla cuando quieras.",
               span(4) - 84, 14, 400, 21, C["text2"], gid="texto")
    footer(s, H - FOOTER_H)
    finish(s, "03_Tus_datos.svg")


# =========================================================================== 04 FECHA Y HORA
OFFICES = [
    ("Comisaría Rambla Guipúscoa", "Rambla de Guipúscoa, 74 · Barcelona", "Citas desde 14 ene", "success"),
    ("Comisaría Mallorca – Granados", "C/ Mallorca, 213 · Barcelona", "Sin citas ahora", "neutral"),
    ("Comisaría de Sabadell", "Sabadell · Barcelona", "Citas desde 21 ene", "success"),
]


def offices(s, x, y, w, selected):
    """Stacked radio rows: full office names and addresses stay readable."""
    with s.g("oficinas"):
        s.text(x, y + 22, "1. Elige oficina", 20, 600)
        for i, (n, a, b, tone) in enumerate(OFFICES):
            ry = y + 44 + i * 76
            sel = i == selected
            with s.g("card/oficina-%d%s" % (i + 1, "-seleccionada" if sel else "")):
                s.rect(x, ry, w, 68, fill=C["primary_50"] if sel else C["white"],
                       stroke=C["primary"] if sel else C["border"], r=12, sw=2 if sel else 1)
                radio(s, x + 20, ry + 24, "", sel, gid="radio/oficina")
                s.text(x + 56, ry + 29, n, 16, 600, maxw=w - 56 - 200)
                s.icon("pin", x + 56, ry + 38, 16, C["text3"])
                s.text(x + 76, ry + 51, a, 14, 400, C["text2"], maxw=w - 76 - 200)
                from svgkit import tw as _tw
                chip_w = round(_tw(b, 13, 500) + 20 + 20)
                chip(s, x + w - 20 - chip_w, ry + 20, b, tone, icon="calendar" if tone == "success" else "calendar-x",
                     size=13, h=28)


def session_bar(s, y):
    with s.g("aviso/sesion"):
        s.rect(MARGIN, y, 1200, 52, fill=C["warning_50"], stroke="#FEDF89", r=10)
        s.icon("clock", MARGIN + 16, y + 14, 24, C["warning"])
        s.text_mid(MARGIN + 52, y + 26, "Reservamos tu sesión durante 04:52 min.", 15, 600, C["warning"])
        s.text_mid(MARGIN + 52 + tw("Reservamos tu sesión durante 04:52 min.", 15, 600) + 8, y + 26,
                   "Te avisaremos 1 minuto antes de que termine.", 15, 400, C["warning"])


def calendar(s, x, y, w, selected_day=19, available=(14, 15, 18, 19, 21, 22, 25, 26, 28)):
    with s.g("calendario"):
        card(s, x, y, w, 420, "calendario")
        s.text(x + 24, y + 40, "Enero 2027", 18, 600)
        with s.g("btn/mes-anterior"):
            s.rect(x + w - 24 - 84, y + 18, 36, 36, fill=C["white"], stroke=C["border"], r=8)
            s.icon("chev-left", x + w - 24 - 84 + 8, y + 26, 20, C["disabled"])
        with s.g("btn/mes-siguiente"):
            s.rect(x + w - 24 - 36, y + 18, 36, 36, fill=C["white"], stroke=C["border"], r=8)
            s.icon("chev-right", x + w - 24 - 36 + 8, y + 26, 20, C["text"])
        cell = (w - 48) / 7
        for i, d in enumerate(["L", "M", "X", "J", "V", "S", "D"]):
            s.text_center(x + 24 + i * cell + cell / 2, y + 84, d, 13, 600, C["text3"])
        # Jan 1 2027 is a Friday -> column index 4
        for day in range(1, 32):
            idx = day - 1 + 4
            cx = x + 24 + (idx % 7) * cell + cell / 2
            cy = y + 120 + (idx // 7) * 52
            with s.g("dia/%02d%s" % (day, "-seleccionado" if day == selected_day else ("-disponible" if day in available else ""))):
                if day == selected_day:
                    s.circle(cx, cy, 20, fill=C["primary"])
                    s.text_center(cx, cy, str(day), 15, 700, C["white"])
                elif day in available:
                    s.circle(cx, cy, 20, fill=C["primary_50"], stroke=C["primary_100"])
                    s.text_center(cx, cy, str(day), 15, 600, C["primary"])
                else:
                    s.text_center(cx, cy, str(day), 15, 400, C["disabled"])
        with s.g("leyenda"):
            ly = y + 400
            s.circle(x + 32, ly - 4, 7, fill=C["primary_50"], stroke=C["primary_100"])
            s.text(x + 46, ly, "Con citas libres", 13, 400, C["text2"])
            s.circle(x + 176, ly - 4, 7, fill=C["primary"])
            s.text(x + 190, ly, "Seleccionado", 13, 400, C["text2"])


def times(s, x, y, w):
    slots = [("09:00", "free"), ("09:20", "full"), ("09:40", "free"), ("10:00", "sel"), ("10:20", "free"),
             ("10:40", "full"), ("11:00", "free"), ("11:40", "free"), ("12:20", "full"), ("13:00", "free"),
             ("13:20", "free"), ("13:40", "full")]
    with s.g("horas"):
        card(s, x, y, w, 420, "horas")
        s.text(x + 24, y + 40, "Martes, 19 de enero", 18, 600)
        s.text(x + 24, y + 66, "8 horas libres · Toca una para elegirla", 14, 400, C["text2"])
        bw = (w - 48 - 24) / 3
        for i, (t, st) in enumerate(slots):
            bx = x + 24 + (i % 3) * (bw + 12)
            by = y + 96 + (i // 3) * 60
            with s.g("hora/%s%s" % (t.replace(":", ""), {"sel": "-seleccionada", "full": "-ocupada"}.get(st, ""))):
                if st == "sel":
                    s.rect(bx, by, bw, 48, fill=C["primary"], r=8)
                    s.icon("check", bx + bw / 2 - 38, by + 15, 18, C["white"], 2.5)
                    s.text_center(bx + bw / 2 + 10, by + 24, t, 16, 700, C["white"])
                elif st == "full":
                    s.rect(bx, by, bw, 48, fill=C["disabled_bg"], stroke=C["border_subtle"], r=8)
                    s.text_center(bx + bw / 2, by + 24, t, 16, 400, C["disabled"])
                    s.line(bx + bw / 2 - 22, by + 24, bx + bw / 2 + 22, by + 24, C["disabled"], 1.5)
                else:
                    s.rect(bx, by, bw, 48, fill=C["white"], stroke=C["border"], r=8)
                    s.text_center(bx + bw / 2, by + 24, t, 16, 600, C["text"])
        s.text(x + 24, y + 400, "Las horas tachadas ya están ocupadas.", 13, 400, C["text2"])


def screen_fecha(empty=False):
    H = 1472
    s = frame(H, "04%s Fecha y hora%s" % ("b" if empty else "", " – sin citas (estado alternativo)" if empty else ""))
    header(s, active="Pedir cita")
    stepper(s, 3)
    y0 = HEADER_H + STEPPER_H
    with s.g("link/volver-datos"):
        s.icon("arrow-left", MARGIN, y0 + 31, 18, C["primary"])
        s.text_mid(MARGIN + 26, y0 + 40, "Volver a tus datos", 15, 600, C["primary"])
    page_title(s, y0 + 64, "Elige oficina, fecha y hora",
               "Solo te mostramos las oficinas de Barcelona que hacen este trámite.")
    session_bar(s, y0 + 160)
    y = y0 + 236
    lw = span(8)
    offices(s, MARGIN, y, lw, 1 if empty else 0)
    y2 = y + 44 + 3 * 76 + 24
    if not empty:
        s.text(MARGIN, y2 + 22, "2. Elige día y hora", 20, 600)
        cw = (lw - 24) / 2
        calendar(s, MARGIN, y2 + 44, cw)
        times(s, MARGIN + cw + 24, y2 + 44, cw)
    else:
        with s.g("estado-vacio/sin-citas"):
            card(s, MARGIN, y2, lw, 464, "estado-vacio")
            cx = MARGIN + lw / 2
            with s.g("ilustracion/calendario-vacio"):
                s.circle(cx, y2 + 96, 56, fill=C["bg"])
                s.icon("calendar-x", cx - 30, y2 + 66, 60, C["text3"], 2)
            t = "No hay citas libres en esta oficina ahora mismo"
            s.text_center(cx, y2 + 196, t, 22, 600)
            s.text_center(cx, y2 + 232, "Las citas se publican periódicamente. Mientras tanto, puedes elegir", 16, 400, C["text2"])
            s.text_center(cx, y2 + 256, "otra oficina de la provincia que tenga horas libres.", 16, 400, C["text2"])
            with s.g("alternativa/oficina-con-citas"):
                ax, aw = MARGIN + 80, lw - 160
                s.rect(ax, y2 + 292, aw, 76, fill=C["success_50"], stroke="#ABEFC6", r=10)
                s.icon("pin", ax + 20, y2 + 318, 24, C["success"])
                s.text(ax + 56, y2 + 324, "Comisaría Rambla Guipúscoa", 16, 600)
                s.text(ax + 56, y2 + 348, "Primera cita libre: jueves, 14 de enero", 14, 400, C["text2"])
                button(s, ax + aw - 20 - 200, y2 + 306, "Ver esta oficina", "primary", w=200, h=48,
                       icon_right="arrow-right", gid="btn/ver-oficina-con-citas")
            button(s, cx - 120, y2 + 392, "Volver a buscar", "secondary", w=240, icon="refresh", gid="btn/volver-a-buscar")
    # side summary
    sx = colx(8)
    rows = [("fingerprint", "Trámite", TRAMITE_CORTO), ("user", "Titular", "Amina Haddad · Y1234567X")]
    if empty:
        rows += [("pin", "Oficina", "Comisaría Mallorca – Granados"), ("calendar", "Fecha y hora", "Sin elegir")]
        summary_card(s, sx, y, span(4), rows, gid="card/resumen", button_label="Confirmar cita", button_kind="disabled",
                     note="Elige una oficina con citas libres para continuar.")
    else:
        rows += [("pin", "Oficina", "Comisaría Rambla Guipúscoa"), ("calendar", "Fecha y hora", "Mar 19 ene 2027 · 10:00")]
        summary_card(s, sx, y, span(4), rows, gid="card/resumen", button_label="Confirmar cita",
                     note="Revisa los datos. Al confirmar recibirás el justificante.")
    footer(s, H - FOOTER_H)
    finish(s, "04b_Sin_citas.svg" if empty else "04_Fecha_y_hora.svg")


# =========================================================================== 05 CONFIRMACIÓN
def screen_confirmacion():
    H = 1448
    s = frame(H, "05 Cita confirmada – justificante")
    header(s, active="Pedir cita")
    stepper(s, 5)
    x0 = colx(2)
    w = span(8)
    y = HEADER_H + STEPPER_H + 56
    with s.g("exito"):
        s.circle(W / 2, y + 36, 36, fill=C["success_50"])
        s.circle(W / 2, y + 36, 26, fill=C["success"])
        s.icon("check", W / 2 - 14, y + 22, 28, C["white"], 3)
        s.text_center(W / 2, y + 112, "Tu cita está confirmada", 36, 700)
        s.text_center(W / 2, y + 152, "Hemos enviado el justificante a amina.haddad@gmail.com y por SMS al +34 612 345 678.",
                      16, 400, C["text2"])
    y += 196
    with s.g("card/justificante"):
        card(s, x0, y, w, 372, "card/justificante", stroke=C["border"])
        s.rect(x0, y, w, 92, fill=C["primary"], r=12)
        s.rect(x0, y + 80, w, 12, fill=C["primary"])
        s.text(x0 + 32, y + 38, "Número de justificante", 14, 500, "#C9D8EE")
        s.text(x0 + 32, y + 72, "C7Q-48K-2PX", 26, 700, C["white"], ls=1)
        with s.g("btn/copiar-justificante"):
            s.rect(x0 + w - 32 - 112, y + 26, 112, 40, fill="none", stroke="#8FAAD3", r=8)
            s.icon("copy", x0 + w - 32 - 112 + 16, y + 36, 20, C["white"])
            s.text_mid(x0 + w - 32 - 112 + 44, y + 46, "Copiar", 15, 600, C["white"])
        cw = (w - 64 - 32) / 2
        rows = [("calendar", "Fecha", "Martes, 19 de enero de 2027"), ("clock", "Hora", "10:00 h"),
                ("pin", "Oficina", "Comisaría Rambla Guipúscoa"), ("building", "Dirección", "Rambla de Guipúscoa, 74"),
                ("fingerprint", "Trámite", TRAMITE), ("user", "Titular", "Amina Haddad · NIE Y1234567X")]
        for i, (ic, lab, val) in enumerate(rows):
            cx = x0 + 32 + (i % 2) * (cw + 32)
            cy = y + 124 + (i // 2) * 84
            with s.g("dato/" + lab.lower()):
                icon_tile(s, cx, cy, ic, 44, "primary")
                s.text(cx + 60, cy + 16, lab, 13, 500, C["text3"])
                s.text(cx + 60, cy + 38, val, 16, 600, maxw=cw - 60)
    y += 372 + 24
    with s.g("acciones"):
        bw = (w - 24) / 2
        button(s, x0, y, "Descargar justificante (PDF)", "primary", w=bw, icon="download", gid="btn/descargar-pdf")
        button(s, x0 + bw + 24, y, "Imprimir justificante", "secondary", w=bw, icon="printer", gid="btn/imprimir")
    y += 48 + 32
    with s.g("card/que-llevar"):
        card(s, x0, y, w, 232, "card/que-llevar")
        s.text(x0 + 32, y + 44, "El día de la cita, lleva", 20, 600)
        items = ["Este justificante (impreso o en el móvil)", "Pasaporte o documento de identidad",
                 "Resolución favorable de tu autorización", "Formulario EX-17 cumplimentado",
                 "Pago de la tasa 790, código 012", "Una fotografía reciente en color"]
        cw = (w - 64 - 32) / 2
        for i, it in enumerate(items):
            cx = x0 + 32 + (i % 2) * (cw + 32)
            cy = y + 76 + (i // 2) * 48
            with s.g("checklist/%d" % (i + 1)):
                s.rect(cx, cy, 24, 24, fill=C["success_50"], r=6)
                s.icon("check", cx + 4, cy + 4, 16, C["success"], 2.5)
                s.text_mid(cx + 36, cy + 12, it, 15, 400, maxw=cw - 36)
    y += 232 + 32
    with s.g("enlaces-finales"):
        link(s, x0, y + 12, "Volver al inicio", 16, arrow=False, gid="link/volver-inicio")
        with s.g("link/anular-esta-cita"):
            s.icon("calendar-x", x0 + w - 150, y + 2, 20, C["error"])
            s.text_mid(x0 + w - 122, y + 12, "Anular esta cita", 16, 600, C["error"])
    footer(s, H - FOOTER_H)
    finish(s, "05_Confirmacion.svg")


# =========================================================================== 00 DESIGN SYSTEM
def contrast(h1, h2):
    def lum(h):
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
    a, b = sorted((lum(h1), lum(h2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def screen_design_system():
    H = 2600
    s = frame(H, "00 Sistema de diseño – Cita Previa Extranjería (rediseño)")
    s.rect(0, 0, W, H, fill=C["white"], gid="bg-white")
    s.rect(0, 0, W, 6, fill=C["accent"])
    with s.g("portada"):
        logo(s, MARGIN, 48)
        s.text(MARGIN, 160, "Sistema de diseño", 44, 700)
        s.text(MARGIN, 196, "Rediseño conceptual de Cita Previa Extranjería (ICP) · Escritorio 1440 px · Fuente Inter",
               17, 400, C["text2"])

    def head(y, t, n):
        with s.g("titulo/" + t.lower()):
            s.text(MARGIN, y, "%02d" % n, 14, 700, C["accent"])
            s.text(MARGIN + 32, y, t, 22, 700)
            s.line(MARGIN, y + 16, MARGIN + 1200, y + 16, C["border_subtle"])

    # ---- colours
    y = 260
    head(y, "Color", 1)
    sw = [("Primario", "primary", "Acciones, enlaces, foco"), ("Primario oscuro", "primary_dark", "Hover / pulsado"),
          ("Primario 50", "primary_50", "Fondos seleccionados"), ("Acento institucional", "accent", "Marca, franja superior"),
          ("Oro", "gold", "Solo en la marca"), ("Texto", "text", "Títulos y texto"), ("Texto 2", "text2", "Texto secundario"),
          ("Borde", "border", "Bordes de campos"), ("Fondo", "bg", "Fondo de página"), ("Éxito", "success", "OK, citas libres"),
          ("Aviso", "warning", "Avisos, tiempo"), ("Error", "error", "Errores, anular")]
    for i, (n, k, use) in enumerate(sw):
        x = MARGIN + (i % 6) * 204
        yy = y + 44 + (i // 6) * 196
        with s.g("color/" + k):
            s.rect(x, yy, 180, 96, fill=C[k], stroke=C["border_subtle"], r=12)
            s.text(x, yy + 122, n, 15, 600)
            s.text(x, yy + 144, C[k], 13, 500, C["text2"])
            ratio = max(contrast(C[k], "#FFFFFF"), contrast(C[k], C["text"]))
            on = "blanco" if contrast(C[k], "#FFFFFF") >= contrast(C[k], C["text"]) else "texto"
            s.text(x, yy + 164, use, 12, 400, C["text3"], maxw=180)
            s.text(x, yy + 182, "Contraste %.1f:1 con %s" % (ratio, on), 12, 500, C["text2"], maxw=180)
    # ---- typography
    y = 760
    head(y, "Tipografía", 2)
    types = [("Display / H1", 44, 700, 54, "Pide cita para tu trámite"), ("H1 página", 32, 700, 40, "Elige oficina, fecha y hora"),
             ("H2 sección", 28, 600, 36, "Trámites más solicitados"), ("H3 tarjeta", 20, 600, 28, "Documento de identidad"),
             ("Cuerpo grande", 18, 400, 28, "Elige la provincia y el trámite."), ("Cuerpo", 16, 400, 24, "Los usamos solo para identificarte."),
             ("Pequeño / etiqueta", 14, 500, 20, "Número de NIE"), ("Nota", 13, 400, 18, "Las horas tachadas ya están ocupadas.")]
    for i, (n, sz, wt, lh, ex) in enumerate(types):
        yy = y + 48 + i * 68
        with s.g("tipo/" + n.split()[0].lower()):
            s.text(MARGIN, yy + 26, n, 14, 600, C["text2"])
            s.text(MARGIN, yy + 46, "Inter %d · %d/%d px" % (wt, sz, lh), 12, 400, C["text3"])
            s.text(colx(3), yy + 34, ex, sz, wt)
    # ---- spacing, grid, radii
    y = 1384
    head(y, "Espaciado, retícula y radios", 3)
    with s.g("espaciado"):
        s.text(MARGIN, y + 56, "Escala de 4 px", 15, 600)
        for i, v in enumerate([4, 8, 12, 16, 24, 32, 48, 64]):
            yy = y + 76 + i * 30
            s.rect(MARGIN + 48, yy, v * 3, 18, fill=C["primary_100"], r=3)
            s.text(MARGIN, yy + 14, "%d" % v, 13, 600, C["text2"])
    with s.g("reticula"):
        gx = colx(4)
        s.text(gx, y + 56, "12 columnas · 78 px · medianil 24 px · márgenes 120 px · contenido 1200 px", 15, 600)
        gw = span(8)
        sc = gw / 1440
        s.rect(gx, y + 76, gw, 200, fill=C["bg"], r=8)
        for i in range(12):
            s.rect(gx + (120 + i * 102) * sc, y + 76, 78 * sc, 200, fill=C["accent"], opacity=0.12)
        s.text(gx + 8, y + 296, "Frame 1440 px", 12, 500, C["text3"])
    with s.g("radios"):
        rx = colx(4)
        yy = y + 330
        for i, (r, n) in enumerate([(6, "6 · chips internos"), (8, "8 · botones, campos"), (12, "12 · tarjetas"), (999, "pill · chips")]):
            s.rect(rx + i * 200, yy, 72, 56, fill=C["primary_50"], stroke=C["primary"], r=min(r, 28))
            s.text(rx + i * 200, yy + 80, n, 13, 500, C["text2"])
    # ---- buttons
    y = 1852
    head(y, "Botones y controles", 4)
    with s.g("botones"):
        bx = MARGIN
        for lab, kind, ic in [("Buscar citas", "primary", "search"), ("Volver", "secondary", "arrow-left"),
                              ("Ver todos", "tertiary", None), ("Confirmar cita", "disabled", None), ("Anular", "danger", "calendar-x")]:
            w = button(s, bx, y + 44, lab, kind, icon=ic, gid="ejemplo/btn-" + kind)
            s.text(bx, y + 116, {"primary": "Primario", "secondary": "Secundario", "tertiary": "Terciario",
                                 "disabled": "Deshabilitado", "danger": "Peligro"}[kind], 12, 500, C["text3"])
            bx += w + 32
        with s.g("ejemplo/foco"):
            s.rect(bx - 3, y + 41, 166, 54, fill="none", stroke=C["primary_100"], r=10, sw=3)
            button(s, bx, y + 44, "Foco teclado", "primary", w=160, gid="ejemplo/btn-foco")
            s.text(bx, y + 116, "Anillo de foco 3 px", 12, 500, C["text3"])
        cx = MARGIN
        chip(s, cx, y + 144, "Policía Nacional", "primary")
        chip(s, cx + 150, y + 144, "Citas desde 14 ene", "success", icon="calendar")
        chip(s, cx + 330, y + 144, "Sin citas ahora", "neutral", icon="calendar-x")
        chip(s, cx + 480, y + 144, "Primera tarjeta", "primary", closable=True)
        checkbox(s, cx + 640, y + 147, "Casilla", True)
        radio(s, cx + 760, y + 147, "Opción", True)
    # ---- inputs
    y = 2080
    head(y, "Campos de formulario", 5)
    fw = (1200 - 4 * 24) / 5
    for i, (st, val, hp) in enumerate([("default", None, None), ("focus", "Y12", None), ("success", "Y1234567X", "Formato correcto"),
                                       ("error", "amina@gmail", "Falta el dominio"), ("disabled", "Barcelona", None)]):
        field(s, MARGIN + i * (fw + 24), y + 40, fw, {"default": "Normal", "focus": "Foco", "success": "Correcto",
                                                      "error": "Error", "disabled": "Deshabilitado"}[st],
              value=val, placeholder="Escribe aquí" if st == "default" else None, state=st, helper=hp,
              gid="ejemplo/campo-" + st)
    # ---- cards & nav & icons
    y = 2280
    head(y, "Tarjetas, navegación e iconos", 6)
    with s.g("ejemplo/tarjeta"):
        x = MARGIN
        card(s, x, y + 40, span(3), 190, "ejemplo/tarjeta")
        icon_tile(s, x + 24, y + 64, "fingerprint")
        s.text(x + 24, y + 146, "Tarjeta de trámite", 18, 600)
        s.text(x + 24, y + 172, "Radio 12 · borde 1 px", 14, 400, C["text2"])
        link(s, x + 24, y + 206, "Ver requisitos", 15)
    with s.g("ejemplo/stepper"):
        x = colx(3)
        s.rect(x, y + 40, span(5), 190, fill=C["bg"], r=12)
        s.text(x + 24, y + 72, "Indicador de pasos", 15, 600)
        for i, (st, n) in enumerate([("done", "Trámite"), ("cur", "Tus datos"), ("todo", "Fecha y hora")]):
            cx = x + 40 + i * 150
            if st == "done":
                s.circle(cx, y + 130, 16, fill=C["primary"])
                s.icon("check", cx - 8, y + 122, 16, C["white"], 2.5)
            elif st == "cur":
                s.circle(cx, y + 130, 16, fill=C["primary_50"], stroke=C["primary"], sw=2)
                s.text_center(cx, y + 130, "2", 15, 700, C["primary"])
            else:
                s.circle(cx, y + 130, 15.5, fill=C["white"], stroke=C["border"])
                s.text_center(cx, y + 130, "3", 15, 600, C["text3"])
            s.text(cx - 16, y + 172, n, 14, 600 if st != "todo" else 500, C["text"] if st != "todo" else C["text3"])
        s.text(x + 24, y + 210, "Hecho · Actual · Pendiente", 12, 500, C["text3"])
    with s.g("iconos"):
        x = colx(8)
        s.text(x, y + 64, "Iconos de línea · 24 px · trazo 2 px", 15, 600)
        names = ["search", "pin", "calendar", "clock", "user", "idcard", "fingerprint", "doc", "passport", "receipt",
                 "camera", "building", "shield", "info", "alert", "check-circle", "download", "printer", "mail", "phone",
                 "globe", "help", "refresh", "filter"]
        for i, n in enumerate(names):
            s.icon(n, x + (i % 8) * 48, y + 88 + (i // 8) * 44, 24, C["text"])
    finish(s, "00_Sistema_de_diseno.svg")


def build_all(problems):
    screen_datos()
    screen_fecha(False)
    screen_fecha(True)
    screen_confirmacion()
    screen_design_system()
    problems.update(P)
