"""Builds the redesigned ICP (Cita Previa Extranjería) screens as Figma-ready SVG files.
Run:  python3 screens.py   -> writes ../svg/*.svg and prints any overflow problems."""
import os
import sys

from svgkit import SVG, C, W, MARGIN, span, colx, tw
from components import (HEADER_H, STEPPER_H, FOOTER_H, button, link, chip, checkbox, radio, field, header,
                        stepper, breadcrumb, footer, card, icon_tile, section_title, summary_card)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "svg")
TRAMITE = "Toma de huella · Expedición de TIE"
PROBLEMS = {}


def frame(height, title):
    s = SVG(W, height, title)
    s.rect(0, 0, W, height, fill=C["bg"], gid="frame-bg")
    return s


def finish(s, name):
    os.makedirs(OUT, exist_ok=True)
    s.save(os.path.join(OUT, name))
    PROBLEMS[name] = s.problems


# =========================================================================== 01 INICIO
def hero_illustration(s, x, y):
    """Vector illustration: calendar card with a booked slot + TIE card + check."""
    with s.g("ilustracion/hero"):
        s.circle(x + 250, y + 170, 160, fill=C["primary_50"])
        s.circle(x + 410, y + 70, 26, fill=C["accent_50"])
        s.circle(x + 70, y + 282, 18, fill="#FDF2C4")
        # calendar card
        with s.g("ilustracion/calendario"):
            s.rect(x + 110, y + 40, 280, 210, fill=C["white"], stroke=C["border"], r=16)
            s.rect(x + 110, y + 40, 280, 56, fill=C["primary"], r=16)
            s.rect(x + 110, y + 76, 280, 20, fill=C["primary"])
            s.text(x + 134, y + 75, "Enero 2027", 18, 600, C["white"])
            for r_ in range(3):
                for c_ in range(6):
                    cx, cy = x + 140 + c_ * 42, y + 120 + r_ * 40
                    if (r_, c_) == (1, 3):
                        s.circle(cx + 10, cy + 10, 17, fill=C["primary"])
                        s.icon("check", cx, cy, 20, C["white"], 2.5)
                    elif (r_ + c_) % 3 == 0:
                        s.rect(cx, cy, 20, 20, fill=C["primary_100"], r=6)
                    else:
                        s.rect(cx, cy, 20, 20, fill=C["bg"], r=6)
        # TIE card
        with s.g("ilustracion/tarjeta-tie"):
            s.rect(x + 20, y + 182, 220, 136, fill=C["white"], stroke=C["border"], r=14)
            s.rect(x + 20, y + 182, 220, 10, fill=C["accent"], r=4)
            s.rect(x + 40, y + 214, 62, 76, fill=C["primary_50"], r=8)
            s.icon("user", x + 51, y + 232, 40, C["primary"])
            s.rect(x + 118, y + 218, 100, 10, fill=C["border"], r=5)
            s.rect(x + 118, y + 240, 76, 10, fill=C["border_subtle"], r=5)
            s.rect(x + 118, y + 262, 88, 10, fill=C["border_subtle"], r=5)
            s.icon("fingerprint", x + 184, y + 270, 32, C["primary"])
        with s.g("ilustracion/sello-ok"):
            s.circle(x + 395, y + 252, 30, fill=C["success"])
            s.icon("check", x + 381, y + 238, 28, C["white"], 3)


def screen_inicio():
    H = 1900
    s = frame(H, "01 Inicio – Cita Previa Extranjería (rediseño)")
    header(s, active="Pedir cita")
    with s.g("hero"):
        s.rect(0, HEADER_H, W, 464, fill=C["white"], gid="hero/bg")
        chip(s, MARGIN, 128, "Policía Nacional · Oficinas de Extranjería", "primary", icon="shield")
        s.wrap(MARGIN, 172, "Pide cita para tu trámite de extranjería", span(7), 44, 700, 54, gid="hero/titulo")
        s.wrap(MARGIN, 290, "Elige la provincia y el trámite, completa tus datos y escoge fecha y hora. "
               "Son 4 pasos y no necesitas registrarte.", span(6), 18, 400, 28, C["text2"], gid="hero/subtitulo")
        hero_illustration(s, colx(7) + 40, 92)
    # ---------------------------------------------------------------- search card
    y = 456
    with s.g("buscador"):
        card(s, MARGIN, y, 1200, 168, "buscador", stroke=C["border"])
        s.text(MARGIN + 32, y + 40, "Empieza aquí", 18, 600)
        f1x, f1w = MARGIN + 32, 300
        f2x = f1x + f1w + 24
        bw = 220
        f2w = MARGIN + 1200 - 32 - bw - 24 - f2x
        field(s, f1x, y + 60, f1w, "1. Provincia", value="Barcelona", icon="pin", select=True, gid="input/provincia")
        field(s, f2x, y + 60, f2w, "2. Trámite", placeholder="Escribe: huella, TIE, NIE, certificado UE…",
              icon="search", gid="input/buscar-tramite")
        button(s, MARGIN + 1200 - 32 - bw, y + 88, "Buscar citas", "primary", w=bw, icon="search", gid="btn/buscar-citas")
    with s.g("ventajas"):
        x = MARGIN
        for ic, t in (("check-circle", "Sin registro previo"), ("check-circle", "Cita gratuita"),
                      ("idcard", "Ten a mano tu NIE o pasaporte"), ("clock", "Reservas la cita en unos minutos")):
            s.icon(ic, x, 648, 20, C["success"] if ic == "check-circle" else C["text2"])
            w = s.text_mid(x + 28, 658, t, 15, 500, C["text2"])
            x += 28 + w + 40
    # ---------------------------------------------------------------- popular procedures
    y = 736
    section_title(s, y, "Trámites más solicitados", "Elige uno para ver qué necesitas y pedir cita.")
    link(s, MARGIN + 1200 - 210, y + 22, "Ver todos los trámites", 16, gid="link/ver-todos-los-tramites")
    cards = [
        ("fingerprint", "Toma de huella (TIE)", "Expedición de la Tarjeta de Identidad de Extranjero tras concederte la autorización.", "Policía Nacional", "primary"),
        ("idcard", "Asignación de NIE", "Obtén tu Número de Identidad de Extranjero para trámites económicos o profesionales.", "Policía Nacional", "primary"),
        ("doc", "Certificado de registro UE", "Para ciudadanos de la Unión Europea que van a residir más de tres meses.", "Policía Nacional", "primary"),
        ("building", "Autorización de residencia", "Presentación de solicitudes y documentación en la Oficina de Extranjería.", "Oficina de Extranjería", "accent"),
    ]
    cy = y + 96
    for i, (ic, t, d, tag, tone) in enumerate(cards):
        x = colx(3 * i)
        with s.g("card/tramite-%d" % (i + 1)):
            card(s, x, cy, span(3), 264, "card/tramite-%d" % (i + 1))
            icon_tile(s, x + 24, cy + 24, ic, 48, tone)
            s.text(x + 24, cy + 106, t, 18, 600, maxw=span(3) - 48)
            s.wrap(x + 24, cy + 118, d, span(3) - 48, 14, 400, 21, C["text2"], gid="descripcion", max_lines=3)
            chip(s, x + 24, cy + 192, tag, tone, size=12, h=24)
            link(s, x + 24, cy + 240, "Ver requisitos", 15, gid="link/ver-requisitos")
    # ---------------------------------------------------------------- how it works
    y = 1144
    with s.g("como-funciona"):
        s.rect(0, y, W, 260, fill=C["white"], gid="como-funciona/bg")
        section_title(s, y + 48, "Cómo funciona")
        steps = [("search", "Elige el trámite", "Busca por palabra clave o elige de la lista."),
                 ("user", "Indica tus datos", "NIE o pasaporte, nombre, nacionalidad y contacto."),
                 ("calendar", "Escoge fecha y hora", "Ves las oficinas con citas libres y sus horarios."),
                 ("receipt", "Guarda el justificante", "Descárgalo o imprímelo y llévalo el día de la cita.")]
        for i, (ic, t, d) in enumerate(steps):
            x = colx(3 * i)
            with s.g("paso/%d" % (i + 1)):
                s.circle(x + 20, y + 140, 20, fill=C["primary"])
                s.text_center(x + 20, y + 140, str(i + 1), 16, 700, C["white"])
                if i < 3:
                    s.line(x + 52, y + 140, x + span(3) + 12, y + 140, C["primary_100"], 2, dash="4 6")
                s.text(x, y + 190, t, 17, 600)
                s.wrap(x, y + 200, d, span(3) - 16, 14, 400, 21, C["text2"], gid="descripcion", max_lines=2)
    # ---------------------------------------------------------------- manage appointment
    y = 1444
    with s.g("gestiona-tu-cita"):
        for i, (ic, t, d, b, kind) in enumerate([
                ("list", "¿Ya tienes cita?", "Consulta la fecha, la hora y la oficina con tu número de justificante.", "Consultar mi cita", "secondary"),
                ("calendar-x", "¿No puedes ir?", "Anula tu cita para liberar el hueco a otra persona.", "Anular cita", "secondary")]):
            x = colx(6 * i)
            with s.g("card/" + ("consultar" if i == 0 else "anular")):
                card(s, x, y, span(6), 144, "card/" + ("consultar" if i == 0 else "anular"))
                icon_tile(s, x + 24, y + 24, ic, 48, "neutral")
                s.text(x + 88, y + 46, t, 18, 600)
                s.wrap(x + 88, y + 58, d, span(6) - 88 - 24 - 190, 14, 400, 21, C["text2"], gid="descripcion", max_lines=2)
                button(s, x + span(6) - 24 - 180, y + 48, b, kind, w=180,
                       gid="btn/" + ("consultar-mi-cita" if i == 0 else "anular-cita"))
    footer(s, H - FOOTER_H)
    finish(s, "01_Inicio.svg")


# =========================================================================== 02 RESULTADOS
def screen_resultados():
    H = 1640
    s = frame(H, "02 Resultados de búsqueda – trámite seleccionado")
    header(s, active="Pedir cita")
    stepper(s, 1)
    y0 = HEADER_H + STEPPER_H
    breadcrumb(s, y0 + 36, ["Inicio", "Barcelona", "Buscar trámite"])
    # compact search bar
    with s.g("buscador-compacto"):
        y = y0 + 64
        field(s, MARGIN, y, span(3), "Provincia", value="Barcelona", icon="pin", select=True, gid="input/provincia")
        field(s, colx(3), y, span(7), "Trámite", value="huella", icon="search", state="focus", gid="input/buscar-tramite")
        button(s, colx(10), y + 28, "Buscar", "primary", w=span(2), icon="search", gid="btn/buscar")
    # --------------------------------------------------------------- filters (left)
    y = y0 + 180
    with s.g("filtros"):
        card(s, MARGIN, y, span(3), 452, "filtros")
        s.icon("filter", MARGIN + 24, y + 24, 20, C["text"])
        s.text(MARGIN + 52, y + 40, "Filtrar", 18, 600)
        with s.g("filtro/organismo"):
            s.text(MARGIN + 24, y + 88, "Organismo", 14, 600, C["text2"])
            checkbox(s, MARGIN + 24, y + 104, "Policía Nacional", True, gid="filtro/policia-nacional")
            checkbox(s, MARGIN + 24, y + 140, "Oficina de Extranjería", False, gid="filtro/oficina-extranjeria")
        s.line(MARGIN + 24, y + 184, MARGIN + span(3) - 24, y + 184, C["border_subtle"])
        with s.g("filtro/situacion"):
            s.text(MARGIN + 24, y + 222, "Tu situación", 14, 600, C["text2"])
            radio(s, MARGIN + 24, y + 238, "Primera tarjeta", True, gid="filtro/primera-tarjeta")
            radio(s, MARGIN + 24, y + 274, "Renovación", False, gid="filtro/renovacion")
            radio(s, MARGIN + 24, y + 310, "Duplicado (pérdida o robo)", False, gid="filtro/duplicado")
            radio(s, MARGIN + 24, y + 346, "Todas", False, gid="filtro/todas")
        button(s, MARGIN + 8, y + 388, "Limpiar filtros", "tertiary", h=40, gid="btn/limpiar-filtros", size=15)
    # --------------------------------------------------------------- results
    x0 = colx(3)
    rw = span(9)
    with s.g("resultados"):
        s.text(x0, y + 26, "3 trámites para «huella»", 24, 600)
        with s.g("filtros-activos"):
            cx = x0
            cx += chip(s, cx, y + 44, "Policía Nacional", "primary", closable=True, h=30, size=14,
                       gid="chip/quitar-policia-nacional") + 8
            chip(s, cx, y + 44, "Primera tarjeta", "primary", closable=True, h=30, size=14, gid="chip/quitar-primera-tarjeta")
        # selected / expanded result
        ry = y + 96
        eh = 568
        with s.g("card/resultado-1-seleccionado"):
            s.rect(x0, ry, rw, eh, fill=C["white"], stroke=C["primary"], r=12, sw=2, gid="card/resultado-1/bg")
            radio(s, x0 + 24, ry + 28, "", True, gid="radio/seleccionar")
            s.text(x0 + 60, ry + 44, "Toma de huella para la expedición de la TIE", 20, 600)
            chip(s, x0 + rw - 24 - 150, ry + 26, "Policía Nacional", "primary", size=12, h=24)
            s.wrap(x0 + 60, ry + 58, "Primera Tarjeta de Identidad de Extranjero, después de recibir la resolución favorable "
                   "de tu autorización de residencia o estancia.", rw - 84, 15, 400, 23, C["text2"], gid="descripcion")
            s.text(x0 + 60, ry + 132, "Nombre oficial: POLICÍA – TOMA DE HUELLA (EXPEDICIÓN DE TARJETA), RENOVACIÓN DE TARJETA DE LARGA DURACIÓN Y DUPLICADO",
                   12, 400, C["text3"], maxw=rw - 84)
            s.line(x0 + 24, ry + 156, x0 + rw - 24, ry + 156, C["border_subtle"])
            with s.g("requisitos"):
                s.text(x0 + 24, ry + 192, "Qué tendrás que llevar a la cita", 17, 600)
                reqs = [("passport", "Pasaporte o documento de identidad en vigor"),
                        ("doc", "Resolución favorable de tu autorización"),
                        ("doc", "Formulario EX-17 cumplimentado"),
                        ("receipt", "Justificante de pago de la tasa 790, código 012"),
                        ("camera", "Una fotografía reciente en color, tamaño carné")]
                colw = (rw - 48 - 24) / 2
                for i, (ic, t) in enumerate(reqs):
                    cx = x0 + 24 + (i % 2) * (colw + 24)
                    cy = ry + 216 + (i // 2) * 64
                    with s.g("requisito/%d" % (i + 1)):
                        s.rect(cx, cy, colw, 52, fill=C["bg"], r=8)
                        s.icon(ic, cx + 14, cy + 14, 24, C["primary"])
                        s.text_mid(cx + 52, cy + 26, t, 15, 500, maxw=colw - 64)
            with s.g("aviso"):
                s.rect(x0 + 24, ry + 412, rw - 48, 52, fill=C["warning_50"], stroke="#FEDF89", r=8)
                s.icon("info", x0 + 40, ry + 426, 22, C["warning"])
                s.text_mid(x0 + 74, ry + 438, "Pide la cita dentro del mes siguiente a la concesión o a tu entrada en España.",
                           15, 500, C["warning"], maxw=rw - 48 - 66)
            button(s, x0 + rw - 24 - 300, ry + eh - 24 - 48, "Continuar con este trámite", "primary", w=300,
                   icon_right="arrow-right", gid="btn/continuar-tramite")
            link(s, x0 + 24, ry + eh - 48, "Ver requisitos completos", 15, gid="link/requisitos-completos")
        # collapsed results
        others = [("Renovación de la TIE de larga duración", "Cuando tu tarjeta de residencia de larga duración va a caducar o ha caducado."),
                  ("Duplicado de la TIE", "Si has perdido tu tarjeta, te la han robado o está deteriorada.")]
        ry += eh + 16
        for i, (t, d) in enumerate(others):
            with s.g("card/resultado-%d" % (i + 2)):
                card(s, x0, ry, rw, 96, "card/resultado-%d" % (i + 2), stroke=C["border"])
                radio(s, x0 + 24, ry + 26, "", False, gid="radio/seleccionar")
                s.text(x0 + 60, ry + 42, t, 18, 600)
                s.text(x0 + 60, ry + 70, d, 15, 400, C["text2"], maxw=rw - 60 - 80)
                chip(s, x0 + rw - 24 - 150, ry + 24, "Policía Nacional", "primary", size=12, h=24)
                s.icon("chev-down", x0 + rw - 44, ry + 58, 20, C["text2"])
            ry += 112
    with s.g("ayuda-no-encuentras"):
        y2 = ry + 16
        s.rect(x0, y2, rw, 72, fill=C["primary_50"], r=12)
        s.icon("help", x0 + 24, y2 + 24, 24, C["primary"])
        s.text_mid(x0 + 60, y2 + 36, "¿No encuentras tu trámite?", 16, 600, C["text"])
        link(s, x0 + 60 + tw("¿No encuentras tu trámite?", 16, 600) + 12, y2 + 36,
             "Ver todos los trámites de Barcelona", 16, gid="link/todos-los-tramites")
    footer(s, H - FOOTER_H)
    finish(s, "02_Resultados.svg")
    return ry


if __name__ == "__main__":
    screen_inicio()
    screen_resultados()
    import screens2  # noqa: E402  (remaining screens)
    screens2.build_all(PROBLEMS)
    bad = 0
    for name, probs in sorted(PROBLEMS.items()):
        for p in probs:
            print(name, p)
            bad += 1
    print("done, %d problems" % bad)
    sys.exit(1 if bad else 0)
