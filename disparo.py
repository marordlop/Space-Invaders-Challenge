"""Puntos 2 y 6: láseres de los jugadores y de las naves enemigas."""
import math
import pygame
import recursos

VEL_DISPARO_JUGADOR = 10
VEL_DISPARO_ENEMIGO = 5


class Disparo:
    def __init__(self, x, y, imagen, vx, vy):
        self.vx, self.vy = vx, vy
        img = recursos.imagen("Lasers/" + imagen)
        if vx != 0:
            # La imagen del láser es vertical: se gira para que apunte hacia donde va
            img = pygame.transform.rotate(img, math.degrees(math.atan2(vx, vy)))
        self.image = img
        self.x, self.y = float(x), float(y)
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)   # punto 4: colisión precisa

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))

    def fuera_de_pantalla(self, pantalla_rect):
        return not self.rect.colliderect(pantalla_rect)

    def draw(self, pantalla):
        pantalla.blit(self.image, self.rect)


def disparo_jugador(x, y, imagen):
    return Disparo(x, y, imagen, 0, -VEL_DISPARO_JUGADOR)


def disparo_enemigo(x, y, objetivo=None):
    """Láser rojo que apunta a `objetivo` (un punto) o va recto hacia abajo."""
    if objetivo is None:
        return Disparo(x, y, "laserRed01.png", 0, VEL_DISPARO_ENEMIGO)
    dx, dy = objetivo[0] - x, objetivo[1] - y
    distancia = math.hypot(dx, dy) or 1
    vx = dx / distancia * VEL_DISPARO_ENEMIGO
    # Velocidad vertical mínima: un enemigo nunca dispara hacia atrás
    vy = max(abs(dy) / distancia * VEL_DISPARO_ENEMIGO, VEL_DISPARO_ENEMIGO * 0.5)
    return Disparo(x, y, "laserRed01.png", vx, vy)
