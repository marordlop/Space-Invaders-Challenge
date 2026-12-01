"""Opcional: los 4 niveles y el progreso (qué niveles están desbloqueados)."""
import os

DURACION_NIVEL = 90_000   # ms: aguantar 1 min 30 s completa el nivel
FICHERO_PROGRESO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progreso.txt")

# Cada nivel cambia el fondo, su velocidad, los meteoritos y los enemigos
NIVELES = [
    {"nombre": "Cinturon de asteroides", "fondo": "darkPurple.png", "vel_fondo": 1,
     "intervalo": 1000, "vel_meteoritos": (1.5, 3.5),
     "cada_enemigo": 15000, "max_enemigos": 1, "espera_disparo": 2200},
    {"nombre": "Nebulosa azul", "fondo": "blue.png", "vel_fondo": 1.5,
     "intervalo": 850, "vel_meteoritos": (2, 4.5),
     "cada_enemigo": 11000, "max_enemigos": 2, "espera_disparo": 1800},
    {"nombre": "Territorio enemigo", "fondo": "purple.png", "vel_fondo": 2,
     "intervalo": 700, "vel_meteoritos": (2.5, 5),
     "cada_enemigo": 8000, "max_enemigos": 3, "espera_disparo": 1500},
    {"nombre": "Espacio profundo", "fondo": "black.png", "vel_fondo": 3,
     "intervalo": 550, "vel_meteoritos": (3, 6),
     "cada_enemigo": 5500, "max_enemigos": 4, "espera_disparo": 1200},
]


def cargar_desbloqueado():
    """Devuelve el nivel más alto que se puede jugar (1 si no hay fichero)."""
    try:
        with open(FICHERO_PROGRESO, "r", encoding="utf-8") as f:
            valor = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        valor = 1
    return max(1, min(len(NIVELES), valor))


def desbloquear(nivel):
    """Desbloquea `nivel` si no lo estaba ya. Nunca vuelve a bloquear nada."""
    actual = cargar_desbloqueado()
    nivel = min(nivel, len(NIVELES))
    if nivel > actual:
        actual = nivel
        with open(FICHERO_PROGRESO, "w", encoding="utf-8") as f:
            f.write(str(actual))
    return actual
