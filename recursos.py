"""Carga de los recursos de Kenney (imágenes, sonidos y fuente).

Cada archivo se carga UNA sola vez y se guarda en un diccionario (caché):
crear cientos de meteoritos o disparos no vuelve a leer el disco.
"""
import os
import pygame

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

# Punto 3: sonidos del juego (nombre interno -> archivo de assets/sounds)
SONIDOS = {
    "disparo": "sfx_laser1.ogg",
    "disparo_enemigo": "sfx_laser2.ogg",
    "explosion": "explosion.wav",
    "dano": "sfx_shieldDown.ogg",
    "powerup": "sfx_shieldUp.ogg",
    "nivel_completado": "sfx_twoTone.ogg",
    "game_over": "sfx_lose.ogg",
    "bloqueado": "sfx_zap.ogg",
}

_imagenes = {}
_sonidos = {}


def imagen(nombre, escala=1.0):
    """Devuelve assets/images/<nombre> (puede llevar subcarpeta), escalada si se pide."""
    clave = (nombre, escala)
    if clave not in _imagenes:
        img = pygame.image.load(os.path.join(CARPETA, "images", nombre)).convert_alpha()
        if escala != 1.0:
            tam = (round(img.get_width() * escala), round(img.get_height() * escala))
            img = pygame.transform.smoothscale(img, tam)
        _imagenes[clave] = img
    return _imagenes[clave]


class _SonidoMudo:
    """Se usa si el ordenador no tiene tarjeta de sonido: el juego funciona igual."""

    def play(self, *args, **kwargs):
        pass


def sonar(nombre):
    """Reproduce el sonido SONIDOS[nombre]."""
    if nombre not in _sonidos:
        try:
            s = pygame.mixer.Sound(os.path.join(CARPETA, "sounds", SONIDOS[nombre]))
            s.set_volume(0.5)
        except (pygame.error, FileNotFoundError):
            s = _SonidoMudo()
        _sonidos[nombre] = s
    _sonidos[nombre].play()


def fuente_kenney(tam):
    """Fuente 'future' de Kenney (solo para títulos: no tiene tildes)."""
    try:
        return pygame.font.Font(os.path.join(CARPETA, "fonts", "kenvector_future.ttf"), tam)
    except (pygame.error, FileNotFoundError):
        return pygame.font.SysFont(None, tam)
