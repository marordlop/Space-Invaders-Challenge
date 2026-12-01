"""Puntos 1 y 7: fondo de Kenney que se desplaza + estrellas con efecto parallax."""
import random
import pygame
import recursos


class Fondo:
    def __init__(self, ancho, alto, imagen, velocidad=1):
        self.ancho, self.alto = ancho, alto
        self.cambiar(imagen, velocidad)
        # Estrellas en 3 capas: capa 1 = lejos (pequeña, oscura, lenta), capa 3 = cerca
        self.estrellas = [[random.uniform(0, ancho), random.uniform(0, alto), random.choice((1, 2, 3))]
                          for _ in range(70)]

    def cambiar(self, imagen, velocidad):
        """Pone el fondo y la velocidad de un nivel."""
        self.baldosa = recursos.imagen("Backgrounds/" + imagen)   # 256x256
        self.velocidad = velocidad
        self.desplazamiento = 0.0

    def update(self):
        alto_baldosa = self.baldosa.get_height()
        # Al llegar a una baldosa entera vuelve a 0: como todas son iguales, no se nota
        self.desplazamiento = (self.desplazamiento + self.velocidad) % alto_baldosa
        for e in self.estrellas:
            e[1] += self.velocidad * e[2] * 0.8      # las cercanas van más rápido
            if e[1] > self.alto:
                e[0] = random.uniform(0, self.ancho)
                e[1] = random.uniform(-20, 0)

    def draw(self, pantalla):
        ancho_b, alto_b = self.baldosa.get_size()
        # Se empieza una baldosa por encima para que arriba nunca quede un hueco
        y = int(self.desplazamiento) - alto_b
        while y < self.alto:
            for x in range(0, self.ancho, ancho_b):
                pantalla.blit(self.baldosa, (x, y))
            y += alto_b
        for x, y, capa in self.estrellas:
            brillo = 90 + capa * 50
            pygame.draw.circle(pantalla, (brillo, brillo, brillo), (int(x), int(y)), 2 if capa == 3 else 1)
