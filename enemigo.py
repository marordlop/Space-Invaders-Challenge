"""Punto 6: nave enemiga de Kenney que baja, se mueve de lado a lado y dispara a los jugadores."""
import math
import random
import pygame
import recursos
from disparo import disparo_enemigo

IMAGENES = [f"enemy{c}{n}.png" for c in ("Black", "Blue", "Green", "Red") for n in range(1, 6)]
ESCALA = 0.5
VIDA = 3          # disparos que aguanta
PUNTOS = 50       # puntos al destruirla
VEL_ENTRADA = 2


class Enemigo:
    def __init__(self, ancho_ventana, espera_disparo, tiempo):
        self.ancho_ventana = ancho_ventana
        self.image = recursos.imagen("Enemies/" + random.choice(IMAGENES), ESCALA)
        self.mask = pygame.mask.from_surface(self.image)
        # Silueta blanca para el destello al recibir un disparo
        self.destello = self.mask.to_surface(setcolor=(255, 255, 255, 200), unsetcolor=(0, 0, 0, 0))
        medio = self.image.get_width() // 2
        self.x = float(random.randint(medio, ancho_ventana - medio))
        self.y = float(-self.image.get_height())
        self.y_objetivo = random.randint(60, 200)     # altura a la que deja de bajar
        self.vx = random.choice((-1, 1)) * random.uniform(1.5, 3)
        self.vida = VIDA
        self.espera_disparo = espera_disparo
        self.proximo_disparo = tiempo + random.randint(800, espera_disparo + 800)
        self.destello_hasta = 0
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def update(self, tiempo, objetivos):
        """Mueve la nave. Devuelve un Disparo si dispara en este fotograma (si no, None).
        `objetivos` = centros de los jugadores vivos."""
        if self.y < self.y_objetivo:
            self.y += VEL_ENTRADA                      # entrando en la pantalla
        else:
            self.x += self.vx                          # de lado a lado, rebotando en los bordes
            medio = self.rect.width / 2
            if self.x < medio or self.x > self.ancho_ventana - medio:
                self.vx = -self.vx
                self.x = max(medio, min(self.ancho_ventana - medio, self.x))
            self.y = self.y_objetivo + 12 * math.sin(tiempo / 400 + self.y_objetivo)  # pequeña ondulación
        self.rect.center = (round(self.x), round(self.y))

        if tiempo >= self.proximo_disparo and self.rect.top >= 0:
            self.proximo_disparo = tiempo + int(self.espera_disparo * random.uniform(0.7, 1.3))
            recursos.sonar("disparo_enemigo")
            objetivo = random.choice(objetivos) if objetivos else None
            return disparo_enemigo(self.rect.centerx, self.rect.bottom, objetivo)
        return None

    def recibir_disparo(self, tiempo):
        """Devuelve True si la nave queda destruida."""
        self.vida -= 1
        self.destello_hasta = tiempo + 80
        return self.vida <= 0

    def draw(self, pantalla, tiempo):
        pantalla.blit(self.image, self.rect)
        if tiempo < self.destello_hasta:
            pantalla.blit(self.destello, self.rect)
