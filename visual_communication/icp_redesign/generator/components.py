"""Shared components of the redesign. Every component is a named group, so in Figma it can be
selected as one hotspot for prototyping (names start with btn/, link/, card/, nav/, input/ ...)."""
from svgkit import C, W, MARGIN, span, colx, tw, slug

HEADER_H = 80
STEPPER_H = 76
FOOTER_H = 232


# ------------------------------------------------------------------ buttons & small controls
def button(s, x, y, label, kind="primary", w=None, h=48, icon=None, icon_right=None, gid=None, size=16):
    """kind: primary | secondary | tertiary | danger-link | disabled"""
    pad = 24 if h >= 48 else 16
    iw = 20 + 8 if icon else 0
    irw = 8 + 20 if icon_right else 0
    content = tw(label, size, 600) + iw + irw
    w = w or round(content + 2 * pad)
    styles = {
        "primary": (C["primary"], None, C["white"]),
        "secondary": (C["white"], C["border"], C["text"]),
        "tertiary": ("none", None, C["primary"]),
        "disabled": (C["disabled_bg"], C["border_subtle"], C["disabled"]),
        "danger": (C["white"], C["error"], C["error"]),
    }
    fill, stroke, fg = styles[kind]
    with s.g(gid or "btn/" + slug(label)):
        s.rect(x, y, w, h, fill=fill, stroke=stroke, r=8, sw=1, gid="container")
        cx = x + (w - content) / 2
        if icon:
            s.icon(icon, cx, y + h / 2 - 10, 20, fg)
            cx += iw
        s.text_mid(cx, y + h / 2, label, size, 600, fg, maxw=w - 2 * 12)
        if icon_right:
            s.icon(icon_right, cx + tw(label, size, 600) + 8, y + h / 2 - 10, 20, fg)
    return w


def link(s, x, cy, label, size=16, color=None, arrow=True, gid=None, weight=600):
    color = color or C["primary"]
    with s.g(gid or "link/" + slug(label)):
        w = s.text_mid(x, cy, label, size, weight, color)
        if arrow:
            s.icon("arrow-right", x + w + 6, cy - 9, 18, color)
            w += 24
    return w


def chip(s, x, y, label, tone="neutral", icon=None, gid=None, size=13, h=26, closable=False):
    tones = {
        "neutral": (C["bg"], C["text2"], C["border_subtle"]),
        "primary": (C["primary_50"], C["primary"], C["primary_100"]),
        "success": (C["success_50"], C["success"], "#ABEFC6"),
        "warning": (C["warning_50"], C["warning"], "#FEDF89"),
        "error": (C["error_50"], C["error"], "#FECDCA"),
        "accent": (C["accent_50"], C["accent"], "#F4C7CD"),
    }
    bg, fg, br = tones[tone]
    iw = 14 + 6 if icon else 0
    cw = 14 + 6 if closable else 0
    w = round(tw(label, size, 500) + 20 + iw + cw)
    with s.g(gid or "chip/" + slug(label)):
        s.rect(x, y, w, h, fill=bg, stroke=br, r=h / 2)
        cx = x + 10
        if icon:
            s.icon(icon, cx, y + h / 2 - 7, 14, fg)
            cx += iw
        s.text_mid(cx, y + h / 2, label, size, 500, fg)
        if closable:
            s.icon("x", cx + tw(label, size, 500) + 6, y + h / 2 - 7, 14, fg)
    return w


def checkbox(s, x, y, label, checked=False, gid=None, meta=None):
    with s.g(gid or "checkbox/" + slug(label)):
        if checked:
            s.rect(x, y, 20, 20, fill=C["primary"], r=4)
            s.icon("check", x + 2, y + 2, 16, C["white"], 2.5)
        else:
            s.rect(x + .5, y + .5, 19, 19, fill=C["white"], stroke=C["border"], r=4, sw=1.5)
        s.text_mid(x + 30, y + 10, label, 15, 400, C["text"])
        if meta:
            s.text_mid(x + 30 + tw(label, 15) + 6, y + 10, meta, 14, 400, C["text3"])


def radio(s, x, y, label, checked=False, gid=None, size=15):
    with s.g(gid or "radio/" + slug(label)):
        s.circle(x + 10, y + 10, 9.25, fill=C["white"], stroke=C["primary"] if checked else C["border"], sw=1.5)
        if checked:
            s.circle(x + 10, y + 10, 5, fill=C["primary"])
        if label:
            s.text_mid(x + 30, y + 10, label, size, 500 if checked else 400, C["text"])


def field(s, x, y, w, label, value=None, placeholder=None, icon=None, state="default", helper=None,
          select=False, gid=None, required=False, h=48):
    """Labelled input. state: default | focus | success | error | disabled. Returns total height."""
    border = {"default": C["border"], "focus": C["primary"], "success": C["success"],
              "error": C["error"], "disabled": C["border_subtle"]}[state]
    with s.g(gid or "input/" + slug(label)):
        s.text_mid(x, y + 10, label, 14, 500, C["text"])
        if required:
            s.text_mid(x + tw(label, 14, 500) + 4, y + 10, "*", 14, 500, C["error"])
        top = y + 28
        if state == "focus":
            s.rect(x - 3, top - 3, w + 6, h + 6, fill="none", stroke=C["primary_100"], r=10, sw=3)
        s.rect(x, top, w, h, fill=C["disabled_bg"] if state == "disabled" else C["white"],
               stroke=border, r=8, sw=1.5 if state in ("focus", "error", "success") else 1)
        tx = x + 16
        if icon:
            s.icon(icon, x + 14, top + h / 2 - 10, 20, C["text3"])
            tx = x + 44
        right_pad = 44 if (select or state in ("success", "error")) else 16
        if value:
            s.text_mid(tx, top + h / 2, value, 16, 400, C["disabled"] if state == "disabled" else C["text"],
                       maxw=x + w - right_pad - tx)
        elif placeholder:
            s.text_mid(tx, top + h / 2, placeholder, 16, 400, C["text3"], maxw=x + w - right_pad - tx)
        if select:
            s.icon("chev-down", x + w - 36, top + h / 2 - 10, 20, C["text2"])
        elif state == "success":
            s.icon("check-circle", x + w - 36, top + h / 2 - 10, 20, C["success"])
        elif state == "error":
            s.icon("alert", x + w - 36, top + h / 2 - 10, 20, C["error"])
        hh = 28 + h
        if helper:
            col = {"error": C["error"], "success": C["success"]}.get(state, C["text3"])
            if state == "error":
                s.icon("info", x, top + h + 8, 16, col)
                s.text_mid(x + 22, top + h + 16, helper, 13, 400, col, maxw=w - 22)
            else:
                s.text_mid(x, top + h + 16, helper, 13, 400, col, maxw=w)
            hh += 28
    return hh


# ------------------------------------------------------------------ page chrome
def logo(s, x, y, light=False):
    with s.g("logo"):
        with s.g("logo/mark"):
            s.rect(x, y, 36, 36, fill=C["accent"], r=8)
            s.rect(x, y + 11, 36, 14, fill=C["gold"])
            s.rect(x, y, 36, 36, fill="none", stroke=C["accent"], r=8, sw=1)
        s.text(x + 48, y + 16, "Cita Previa Extranjería", 17, 700, C["white"] if light else C["text"])
        s.text(x + 48, y + 33, "Administración Electrónica", 13, 400, "#C2CADB" if light else C["text2"])


def header(s, active=None):
    with s.g("header"):
        s.rect(0, 0, W, HEADER_H, fill=C["white"], gid="bg")
        s.rect(0, 0, W, 4, fill=C["accent"], gid="brand-stripe")
        s.line(0, HEADER_H - .5, W, HEADER_H - .5, C["border_subtle"])
        with s.g("nav/logo-home"):
            logo(s, MARGIN, 24)
        with s.g("nav/main"):
            items = ["Pedir cita", "Consultar mi cita", "Anular cita", "Ayuda"]
            # right-aligned: language pill first
            lang_w = 84
            lx = MARGIN + 1200 - lang_w
            with s.g("nav/idioma"):
                s.rect(lx, 22, lang_w, 40, fill=C["white"], stroke=C["border"], r=8)
                s.icon("globe", lx + 12, 32, 20, C["text2"])
                s.text_mid(lx + 38, 42, "ES", 15, 600, C["text"])
                s.icon("chev-down", lx + 60, 34, 16, C["text2"])
            x = lx - 32
            for it in reversed(items):
                wdt = tw(it, 15, 500)
                x -= wdt
                with s.g("nav/" + slug(it)):
                    is_active = it == active
                    s.text_mid(x, 42, it, 15, 600 if is_active else 500, C["primary"] if is_active else C["text"])
                    if is_active:
                        s.rect(x, HEADER_H - 3, wdt, 3, fill=C["primary"], gid="active-indicator")
                x -= 32


STEPS = ["Trámite", "Tus datos", "Fecha y hora", "Confirmación"]


def stepper(s, current, y=HEADER_H):
    """current: 1..4 ; steps before current are done. current=5 -> all done."""
    with s.g("stepper"):
        s.rect(0, y, W, STEPPER_H, fill=C["white"], gid="bg")
        s.line(0, y + STEPPER_H - .5, W, y + STEPPER_H - .5, C["border_subtle"])
        seg = 1200 / 4
        cy = y + STEPPER_H / 2
        for i, name in enumerate(STEPS, start=1):
            x0 = MARGIN + (i - 1) * seg
            done, cur = i < current, i == current
            with s.g("step/%d-%s" % (i, slug(name))):
                if done:
                    s.circle(x0 + 16, cy, 16, fill=C["primary"])
                    s.icon("check", x0 + 8, cy - 8, 16, C["white"], 2.5)
                elif cur:
                    s.circle(x0 + 16, cy, 16, fill=C["primary_50"], stroke=C["primary"], sw=2)
                    s.text_center(x0 + 16, cy, str(i), 15, 700, C["primary"])
                else:
                    s.circle(x0 + 16, cy, 15.5, fill=C["white"], stroke=C["border"], sw=1)
                    s.text_center(x0 + 16, cy, str(i), 15, 600, C["text3"])
                s.text(x0 + 44, cy - 3, "Paso %d de 4" % i, 12, 500, C["text3"])
                s.text(x0 + 44, cy + 15, name, 15, 600 if (cur or done) else 500,
                       C["text"] if (cur or done) else C["text3"])
                if i < 4:
                    lx0 = x0 + 44 + max(tw(name, 15, 600), tw("Paso 1 de 4", 12, 500)) + 16
                    s.line(lx0, cy, x0 + seg - 16, cy, C["primary"] if done else C["border"], 2)


def breadcrumb(s, y, items):
    with s.g("breadcrumb"):
        x = MARGIN
        for i, it in enumerate(items):
            last = i == len(items) - 1
            with s.g(("breadcrumb/" if not last else "breadcrumb/actual-") + slug(it)):
                w = s.text_mid(x, y, it, 14, 500 if last else 400, C["text"] if last else C["primary"])
            x += w
            if not last:
                s.icon("chev-right", x + 6, y - 8, 16, C["text3"])
                x += 28


def footer(s, y):
    with s.g("footer"):
        s.rect(0, y, W, FOOTER_H, fill=C["footer"], gid="bg")
        logo(s, MARGIN, y + 48, light=True)
        s.wrap(MARGIN, y + 100, "Cita previa para trámites de extranjería ante la Policía Nacional y las Oficinas de Extranjería.",
               span(4), 14, 400, 22, "#C2CADB", gid="descripcion")
        cols = [("Gestiones", ["Pedir cita", "Consultar mi cita", "Anular cita"]),
                ("Ayuda", ["Preguntas frecuentes", "Qué documentos llevar", "Contacto"]),
                ("Sitio", ["Accesibilidad", "Aviso legal", "Protección de datos"])]
        for k, (title, links) in enumerate(cols):
            x = colx(6 + 2 * k)
            with s.g("footer/" + slug(title)):
                s.text(x, y + 62, title, 14, 600, C["white"])
                for j, l in enumerate(links):
                    s.text(x, y + 94 + j * 28, l, 14, 400, "#C2CADB")
        s.line(MARGIN, y + FOOTER_H - 52, MARGIN + 1200, y + FOOTER_H - 52, "#24324A")
        s.text(MARGIN, y + FOOTER_H - 22,
               "Rediseño conceptual · Proyecto académico de comunicación visual · No es un sitio oficial", 13, 400, "#8C97AB")
        s.text_right(MARGIN + 1200, y + FOOTER_H - 26, "Contenido de ejemplo", 13, 400, "#8C97AB")


def card(s, x, y, w, h, gid, fill=None, stroke=None, r=12):
    s.rect(x, y, w, h, fill=fill or C["white"], stroke=stroke or C["border_subtle"], r=r, gid=gid + "/bg")


def icon_tile(s, x, y, name, size=48, tone="primary"):
    bg, fg = {"primary": (C["primary_50"], C["primary"]), "accent": (C["accent_50"], C["accent"]),
              "success": (C["success_50"], C["success"]), "neutral": (C["bg"], C["text2"])}[tone]
    with s.g("icon-tile/" + name):
        s.rect(x, y, size, size, fill=bg, r=10)
        isz = round(size * 0.5)
        s.icon(name, x + (size - isz) / 2, y + (size - isz) / 2, isz, fg)


def section_title(s, y, title, subtitle=None, x=MARGIN):
    with s.g("section-title/" + slug(title)):
        s.text(x, y + 28, title, 28, 600, C["text"])
        if subtitle:
            s.text(x, y + 62, subtitle, 16, 400, C["text2"])


def summary_card(s, x, y, w, rows, title="Resumen de tu cita", gid="card/resumen", button_label=None,
                 button_kind="primary", note=None, extra_link=None):
    """rows: list of (icon, label, value[, link])"""
    pad = 24
    # height estimate
    h = pad + 28 + 16
    h += len(rows) * 72
    if button_label:
        h += 16 + 48
    if extra_link:
        h += 44
    if note:
        h += 56
    h += pad - 8
    with s.g(gid):
        card(s, x, y, w, h, gid)
        s.text(x + pad, y + pad + 20, title, 18, 600, C["text"])
        yy = y + pad + 44
        for row in rows:
            ic, lab, val = row[:3]
            lk = row[3] if len(row) > 3 else None
            with s.g("resumen/" + slug(lab)):
                s.line(x + pad, yy, x + w - pad, yy, C["border_subtle"])
                s.icon(ic, x + pad, yy + 16, 20, C["text3"])
                s.text(x + pad + 32, yy + 28, lab, 13, 500, C["text3"])
                s.text(x + pad + 32, yy + 52, val, 15, 500, C["text"], maxw=w - 2 * pad - 32 - (64 if lk else 0))
                if lk:
                    with s.g("link/cambiar-" + slug(lab)):
                        s.text_right(x + w - pad, yy + 26, lk, 14, 600, C["primary"])
            yy += 72
        if button_label:
            yy += 16
            button(s, x + pad, yy, button_label, button_kind, w=w - 2 * pad,
                   icon_right="arrow-right" if button_kind == "primary" else None)
            yy += 48
        if extra_link:
            with s.g("link/" + slug(extra_link)):
                s.text_center(x + w / 2, yy + 24, extra_link, 15, 600, C["primary"])
            yy += 44
        if note:
            with s.g("nota"):
                s.icon("info", x + pad, yy + 14, 18, C["text3"])
                s.wrap(x + pad + 28, yy + 8, note, w - 2 * pad - 28, 13, 400, 20, C["text2"], gid="nota/texto")
            yy += 56
    return h
