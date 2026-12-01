"""Efectos visuales: explosiones y puntos flotantes ("+20")."""
import random
import pygame
import recursos

COLORES = [(255, 240, 150), (255, 180, 60), (255, 110, 40), (200, 200, 200)]


class Explosion:
    """Destello de Kenney (star1) que crece y se desvanece + partículas que salen despedidas."""

    def __init__(self, centro, tam=40):
        self.x, self.y = centro
        self.tam = tam
        self.fotograma = 0
        self.duracion = 30   # fotogramas (medio segundo a 60 FPS)
        self.estrella = recursos.imagen("Effects/star1.png")
        self.particulas = []
        for _ in range(max(8, tam // 3)):
            vx = random.uniform(-1, 1) * tam / 12
            vy = random.uniform(-1, 1) * tam / 12
            self.particulas.append([self.x, self.y, vx, vy, random.choice(COLORES), random.randint(2, 4)])

    def update(self):
        self.fotograma += 1
        for p in self.particulas:
            p[0] += p[2]
            p[1] += p[3]
            p[2] *= 0.93     # las partículas se frenan
            p[3] *= 0.93

    def terminado(self):
        return self.fotograma >= self.duracion

    def draw(self, pantalla):
        progreso = self.fotograma / self.duracion          # de 0 a 1
        if progreso < 0.5:
            escala = self.tam / 24 * (0.5 + progreso * 2)
            img = pygame.transform.rotozoom(self.estrella, self.fotograma * 6, escala)
            img.set_alpha(int(255 * (1 - progreso * 2)))
            pantalla.blit(img, img.get_rect(center=(round(self.x), round(self.y))))
        for x, y, _, _, color, radio in self.particulas:
            pygame.draw.circle(pantalla, color, (round(x), round(y)), max(1, round(radio * (1 - progreso))))


class TextoFlotante:
    """Puntos que suben y desaparecen donde se ha destruido algo."""

    def __init__(self, texto, centro, fuente, color=(255, 230, 0)):
        self.surf = fuente.render(texto, True, color)
        self.x, self.y = centro
        self.fotograma = 0
        self.duracion = 45

    def update(self):
        self.fotograma += 1
        self.y -= 1

    def terminado(self):
        return self.fotograma >= self.duracion

    def draw(self, pantalla):
        self.surf.set_alpha(int(255 * (1 - self.fotograma / self.duracion)))
        pantalla.blit(self.surf, self.surf.get_rect(center=(round(self.x), round(self.y))))
