"""Tiny SVG builder for Figma-friendly screens.

- Every element is a plain vector (rect, circle, path, line, text) inside named <g id> groups,
  which Figma imports as named groups/layers.
- Text stays <text> (one element per line) so Figma imports it as editable text layers.
- Text widths are measured with the real Inter font, so overflow is caught at build time.
"""
from contextlib import contextmanager
from xml.sax.saxutils import escape
import re

from PIL import ImageFont

FONT_DIR = "/usr/share/fonts/opentype/inter/"
FONT_FILES = {400: "Inter-Regular.otf", 500: "Inter-Medium.otf", 600: "Inter-SemiBold.otf", 700: "Inter-Bold.otf"}
_fonts = {}

# ------------------------------------------------------------------ design tokens
C = {
    "primary": "#1F4E8C", "primary_dark": "#163A69", "primary_50": "#EEF4FB", "primary_100": "#D5E3F5",
    "accent": "#A6192E", "accent_50": "#FBEBED", "gold": "#F2B705",
    "text": "#101828", "text2": "#475467", "text3": "#667085",
    "border": "#D0D5DD", "border_subtle": "#EAECF0", "bg": "#F5F7FA", "white": "#FFFFFF",
    "success": "#067647", "success_50": "#ECFDF3", "warning": "#B54708", "warning_50": "#FFFAEB",
    "error": "#B42318", "error_50": "#FEF3F2", "disabled": "#98A2B3", "disabled_bg": "#F2F4F7",
    "footer": "#0E1B2E",
}
W = 1440
MARGIN = 120
COL = 78
GUT = 24


def colx(i):
    return MARGIN + i * (COL + GUT)


def span(n):
    return n * COL + (n - 1) * GUT


def font(size, weight):
    key = (size, weight)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FONT_DIR + FONT_FILES[weight], size)
    return _fonts[key]


def tw(text, size, weight=400):
    return font(size, weight).getlength(text)


def slug(s):
    s = s.lower()
    for a, b in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n"), ("ü", "u")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48]


# ------------------------------------------------------------------ icons (24 x 24, stroke 2)
ICONS = {
    "search": '<circle cx="11" cy="11" r="7"/><path d="M16.5 16.5L21 21"/>',
    "chev-down": '<path d="M6 9l6 6 6-6"/>',
    "chev-right": '<path d="M9 6l6 6-6 6"/>',
    "chev-left": '<path d="M15 6l-6 6 6 6"/>',
    "arrow-right": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "calendar-x": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M10 13.5l4 4M14 13.5l-4 4"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "pin": '<path d="M12 21s-7-6.2-7-12a7 7 0 0 1 14 0c0 5.8-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-7 8-7s8 3 8 7"/>',
    "doc": '<path d="M6 3h8l5 5v13H6z"/><path d="M14 3v5h5M9 13h7M9 17h7"/>',
    "fingerprint": '<path d="M5 10a7.5 7.5 0 0 1 14 0"/><path d="M7.5 20c-1-2-1.5-4-1.5-6.5a6 6 0 0 1 12 0"/>'
                   '<path d="M9.5 13.5a2.5 2.5 0 0 1 5 0c0 2.5.3 4.6 1.3 6.5"/><path d="M12 13.5c0 3 .6 5.2 2 7"/>'
                   '<path d="M18 16.5c0 1.2-.1 2.3-.4 3.3"/><path d="M9.5 17c.2 1.4.6 2.6 1.3 3.7"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 3.6 5.5 3.6 9s-1.1 6.5-3.6 9c-2.5-2.5-3.6-5.5-3.6-9S9.5 5.5 12 3z"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.6v.4"/>',
    "alert": '<path d="M12 3.5l9.5 16.5h-19z"/><path d="M12 10v4.5M12 17.3v.4"/>',
    "check-circle": '<circle cx="12" cy="12" r="9"/><path d="M8 12.3l2.8 2.8L16.2 9.6"/>',
    "x": '<path d="M6 6l12 12M18 6L6 18"/>',
    "download": '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    "printer": '<path d="M7 9V3h10v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
    "refresh": '<path d="M20 12a8 8 0 1 1-2.3-5.7L20 8.6"/><path d="M20 3.5v5.1h-5.1"/>',
    "idcard": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2"/><path d="M5.8 16c.6-1.4 1.8-2 3.2-2s2.6.6 3.2 2M14.5 10h4M14.5 14h4"/>',
    "building": '<path d="M4 21V6l8-3 8 3v15M2 21h20M9.5 21v-4h5v4M8 9h2M14 9h2M8 13h2M14 13h2"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9.6 9.3a2.5 2.5 0 0 1 4.8 1c0 1.7-2.4 2.1-2.4 3.7M12 17.3v.4"/>',
    "camera": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7l2-3h4l2 3"/><circle cx="12" cy="13.5" r="3.5"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M8.6 12l2.4 2.4 4.4-4.6"/>',
    "receipt": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    "passport": '<rect x="5" y="3" width="14" height="18" rx="2"/><circle cx="12" cy="10" r="3"/><path d="M9 16h6"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.5M4 12h.5M4 18h.5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "filter": '<path d="M4 5h16l-6 7.5V19l-4 2v-8.5z"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
}


class SVG:
    def __init__(self, width, height, title):
        self.w, self.h, self.title = width, height, title
        self.out = []
        self.depth = 1
        self.problems = []

    # --------------------------------------------------------------- structure
    def _add(self, s):
        self.out.append("  " * self.depth + s)

    @contextmanager
    def g(self, gid, transform=None):
        t = ' transform="%s"' % transform if transform else ""
        self._add('<g id="%s"%s>' % (escape(gid, {'"': "&quot;"}), t))
        self.depth += 1
        try:
            yield
        finally:
            self.depth -= 1
            self._add("</g>")

    # --------------------------------------------------------------- shapes
    def rect(self, x, y, w, h, fill="none", stroke=None, r=0, sw=1, gid=None, dash=None, opacity=None):
        a = ['x="%g" y="%g" width="%g" height="%g"' % (x, y, w, h)]
        if r:
            a.append('rx="%g"' % r)
        a.append('fill="%s"' % fill)
        if stroke:
            a.append('stroke="%s" stroke-width="%g"' % (stroke, sw))
        if dash:
            a.append('stroke-dasharray="%s"' % dash)
        if opacity is not None:
            a.append('opacity="%g"' % opacity)
        if gid:
            a.insert(0, 'id="%s"' % gid)
        self._add("<rect %s/>" % " ".join(a))

    def circle(self, cx, cy, r, fill="none", stroke=None, sw=1, gid=None):
        a = 'cx="%g" cy="%g" r="%g" fill="%s"' % (cx, cy, r, fill)
        if stroke:
            a += ' stroke="%s" stroke-width="%g"' % (stroke, sw)
        if gid:
            a = 'id="%s" ' % gid + a
        self._add("<circle %s/>" % a)

    def line(self, x1, y1, x2, y2, stroke, sw=1, dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self._add('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g"%s/>' % (x1, y1, x2, y2, stroke, sw, d))

    def path(self, d, fill="none", stroke=None, sw=2, gid=None):
        a = 'd="%s" fill="%s"' % (d, fill)
        if stroke:
            a += ' stroke="%s" stroke-width="%g" stroke-linecap="round" stroke-linejoin="round"' % (stroke, sw)
        if gid:
            a = 'id="%s" ' % gid + a
        self._add("<path %s/>" % a)

    def icon(self, name, x, y, size=24, color=None, sw=2):
        color = color or C["text"]
        s = size / 24.0
        self._add('<g id="icon/%s" transform="translate(%g %g) scale(%g)" fill="none" stroke="%s" stroke-width="%g" '
                  'stroke-linecap="round" stroke-linejoin="round">%s</g>' % (name, x, y, s, color, sw / s, ICONS[name]))

    # --------------------------------------------------------------- text
    def text(self, x, baseline, s, size=16, weight=400, fill=None, maxw=None, gid=None, ls=None):
        fill = fill or C["text"]
        w = tw(s, size, weight)
        if maxw is not None and w > maxw + 0.5:
            self.problems.append("OVERFLOW %.0f>%.0f px: %r" % (w, maxw, s))
        a = 'x="%g" y="%g" font-family="Inter" font-size="%g" font-weight="%d" fill="%s"' % (x, baseline, size, weight, fill)
        if ls:
            a += ' letter-spacing="%g"' % ls
        if gid:
            a = 'id="%s" ' % gid + a
        self._add("<text %s>%s</text>" % (a, escape(s)))
        return w

    def text_mid(self, x, cy, s, size=16, weight=400, fill=None, maxw=None, gid=None):
        """Left-aligned text vertically centred on cy (cap-height centring)."""
        return self.text(x, round(cy + size * 0.365, 1), s, size, weight, fill, maxw, gid)

    def text_center(self, cx, cy, s, size=16, weight=400, fill=None, maxw=None, gid=None):
        w = tw(s, size, weight)
        return self.text(round(cx - w / 2, 1), round(cy + size * 0.365, 1), s, size, weight, fill, maxw, gid)

    def text_right(self, rx, cy, s, size=16, weight=400, fill=None):
        w = tw(s, size, weight)
        return self.text(round(rx - w, 1), round(cy + size * 0.365, 1), s, size, weight, fill)

    def wrap(self, x, top, s, maxw, size=16, weight=400, lh=None, fill=None, gid="text-block", max_lines=None):
        """Word-wrapped paragraph; one <text> per line inside a group. Returns the block height."""
        lh = lh or round(size * 1.5)
        words, lines, cur = s.split(), [], ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if tw(t, size, weight) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        if max_lines and len(lines) > max_lines:
            self.problems.append("TOO MANY LINES (%d>%d): %r" % (len(lines), max_lines, s[:50]))
        with self.g(gid):
            for i, ln in enumerate(lines):
                self.text(x, round(top + i * lh + (lh - size) / 2 + size * 0.75, 1), ln, size, weight, fill, maxw)
        return len(lines) * lh

    # --------------------------------------------------------------- output
    def save(self, path):
        head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" fill="none">\n'
                '  <title>%s</title>\n' % (self.w, self.h, self.w, self.h, escape(self.title)))
        body = "\n".join(self.out)
        with open(path, "w", encoding="utf-8") as f:
            f.write(head + body + "\n</svg>\n")
