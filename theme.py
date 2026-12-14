"""All colours, by theme. Widgets register a paint function, so switching repaints them in place."""
from kivy.utils import get_color_from_hex

LIGHT = {
    "header": "#075E54", "header_button": "#128C7E", "avatar": "#25D366", "accent": "#00A884",
    "background": "#EFEAE2", "user_bubble": "#D9FDD3", "bot_bubble": "#FFFFFF", "notice_bubble": "#FFF3C4",
    "text": "#111B21", "muted": "#667781", "panel": "#FFFFFF", "row": "#F0F2F5", "input": "#FFFFFF",
    "danger": "#D9534F", "download": "#128C7E", "disabled": "#8696A0", "nav": "#000000",
}
DARK = dict(LIGHT, header="#1F2C34", header_button="#2A3942", avatar="#00A884", background="#0B141A",
            user_bubble="#005C4B", bot_bubble="#202C33", notice_bubble="#3D361C", text="#E9EDEF",
            muted="#9AAAB3", panel="#111B21", row="#202C33", input="#2A3942", disabled="#52656F",
            download="#1C7F70",
            nav="#0B141A")
AMOLED = dict(DARK, header="#000000", header_button="#1C1C1E", background="#000000",
              user_bubble="#00382D", bot_bubble="#121212", notice_bubble="#24200F", panel="#0A0A0A",
              row="#161616", input="#161616", nav="#000000")

THEMES = {"light": ("Light", LIGHT), "dark": ("Dark", DARK), "amoled": ("AMOLED", AMOLED)}
current = "light"


def use(name):
    global current
    current = name if name in THEMES else "light"


def rgba(token):
    return get_color_from_hex(THEMES[current][1][token])


def themed(widget, paint):
    """Paints now, and again on every theme change while the widget is on screen."""
    widget.__dict__.setdefault("painters", []).append(paint)
    paint()


def repaint(roots):
    for root in roots:
        for widget in root.walk(restrict=True):
            for paint in getattr(widget, "painters", ()):
                paint()
