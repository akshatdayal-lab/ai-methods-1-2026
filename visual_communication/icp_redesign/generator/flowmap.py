"""Prototype flow map (vector) – screens as boxes, interactions as labelled arrows."""
import os
from svgkit import SVG, C, tw
s = SVG(1440, 900, "Mapa de prototipo – flujo de interacción")
s.rect(0, 0, 1440, 900, fill=C["white"], gid="frame-bg")
s.rect(0, 0, 1440, 6, fill=C["accent"])
s.text(120, 80, "Mapa del prototipo", 36, 700)
s.text(120, 114, "Recorrido principal (azul) y estado alternativo sin citas (naranja). Inicio del flujo: 01 Inicio.", 16, 400, C["text2"])
B = {"01": (120, 200, "01 Inicio"), "02": (440, 200, "02 Resultados"), "03": (760, 200, "03 Tus datos"),
     "04": (1080, 200, "04 Fecha y hora"), "04b": (1080, 560, "04b Sin citas"), "05": (760, 560, "05 Confirmación")}
BW, BH = 240, 150
for k, (x, y, t) in B.items():
    with s.g("pantalla/" + k):
        s.rect(x, y, BW, BH, fill=C["bg"], stroke=C["primary"] if k != "04b" else C["warning"], r=12, sw=2)
        s.rect(x, y, BW, 28, fill=C["primary"] if k != "04b" else C["warning"], r=12)
        s.rect(x, y + 16, BW, 12, fill=C["primary"] if k != "04b" else C["warning"])
        s.text(x + 16, y + 20, t, 14, 600, C["white"])
        for i in range(3):
            s.rect(x + 16, y + 48 + i * 26, BW - 32 - i * 40, 12, fill=C["border_subtle"], r=6)
s.circle(120 - 24, 275, 10, fill=C["success"]); s.text(70, 252, "Inicio", 12, 600, C["success"])
def arrow(x1, y1, x2, y2, label, col, lx, ly, gid):
    with s.g("flecha/" + gid):
        s.line(x1, y1, x2, y2, col, 2.5)
        import math
        a = math.atan2(y2 - y1, x2 - x1)
        p1 = (x2 - 12 * math.cos(a - .45), y2 - 12 * math.sin(a - .45)); p2 = (x2 - 12 * math.cos(a + .45), y2 - 12 * math.sin(a + .45))
        s.path("M%g %g L%g %g L%g %gZ" % (x2, y2, p1[0], p1[1], p2[0], p2[1]), fill=col)
        w = tw(label, 13, 600) + 16
        s.rect(lx - w / 2, ly - 13, w, 26, fill=C["white"], stroke=col, r=13)
        s.text(lx - w / 2 + 8, ly + 4.7, label, 13, 600, col)
P, O = C["primary"], C["warning"]
arrow(360, 250, 440, 250, "Buscar citas", P, 400, 178, "01-02")
arrow(680, 250, 760, 250, "Continuar", P, 720, 178, "02-03")
arrow(1000, 250, 1080, 250, "Continuar", P, 1040, 178, "03-04")
arrow(1200, 350, 1200, 560, "Oficina sin citas", O, 1128, 440, "04-04b")
arrow(1230, 560, 1230, 350, "Ver esta oficina", O, 1290, 500, "04b-04")
arrow(1080, 330, 1000, 600, "Confirmar cita", P, 1010, 470, "04-05")
arrow(760, 650, 240, 350, "Volver al inicio", P, 470, 520, "05-01")
arrow(440, 300, 360, 300, "Inicio (migas)", P, 400, 378, "02-01")
arrow(760, 300, 680, 300, "Volver", P, 720, 378, "03-02")
arrow(1080, 300, 1000, 300, "Volver", P, 1040, 378, "04-03")
with s.g("leyenda"):
    s.text(120, 800, "Todas las pantallas: el logo y «Pedir cita» del menú llevan a 01 Inicio. Transición recomendada: Smart animate / Dissolve 250 ms.", 14, 400, C["text2"])
s.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "svg", "06_Mapa_prototipo.svg"))
print(s.problems or "ok")
