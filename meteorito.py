"""Puntos 4 y 5: meteoritos de Kenney que giran, chocan con precisión y se parten."""
import random
import pygame
import recursos

IMAGENES = {
    "Brown": {
        "grande": ["meteorBrown_big1.png", "meteorBrown_big2.png", "meteorBrown_big3.png", "meteorBrown_big4.png"],
        "mediano": ["meteorBrown_med1.png", "meteorBrown_med3.png"],
        "pequeno": ["meteorBrown_small1.png", "meteorBrown_small2.png"],
    },
    "Grey": {
        "grande": ["meteorGrey_big1.png", "meteorGrey_big2.png", "meteorGrey_big3.png", "meteorGrey_big4.png"],
        "mediano": ["meteorGrey_med1.png", "meteorGrey_med2.png"],
        "pequeno": ["meteorGrey_small1.png", "meteorGrey_small2.png"],
    },
}
PUNTOS = {"grande": 20, "mediano": 10, "pequeno": 5}        # punto 2: puntos extra al destruirlo
HIJO = {"grande": "mediano", "mediano": "pequeno"}          # punto 5: en qué se parte
TROZOS = 2
PROBABILIDAD = {"grande": 3, "mediano": 2, "pequeno": 1}    # qué tamaños salen más


def tamano_aleatorio():
    tamanos = list(PROBABILIDAD)
    return random.choices(tamanos, weights=[PROBABILIDAD[t] for t in tamanos])[0]


class Meteorito:
    def __init__(self, ancho_ventana, tamano, rango_vel=(2, 5), color=None, centro=None, velocidad=None):
        self.ancho_ventana = ancho_ventana
        self.tamano = tamano
        self.color = color or random.choice(list(IMAGENES))   # marrón o gris
        nombre = random.choice(IMAGENES[self.color][tamano])
        # Reto 2 (tamaños aleatorios): además del tipo, una escala al azar
        self.original = recursos.imagen("Meteors/" + nombre, random.choice((0.9, 1.0, 1.1)))

        if centro is None:
            # Meteorito nuevo: x al azar, siempre entero dentro del ancho, justo encima de la ventana
            medio = self.original.get_width() // 2
            centro = (random.randint(medio, ancho_ventana - medio), -self.original.get_height() // 2)
        if velocidad is None:
            velocidad = (random.uniform(-1, 1), random.uniform(*rango_vel))
        self.x, self.y = centro
        self.vx, self.vy = velocidad

        # Punto 4: ángulo inicial y velocidad de giro (y sentido) aleatorios
        self.angulo = random.uniform(0, 360)
        self.giro = random.choice((-1, 1)) * random.uniform(0.5, 3.0)
        self.actualizar_imagen()

    def actualizar_imagen(self):
        """Punto 4: se gira SIEMPRE la imagen original (girar la ya girada la deformaría)
        y se recalculan el rect (centrado en el mismo punto) y la máscara."""
        self.image = pygame.transform.rotate(self.original, self.angulo)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))
        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        # Rebote en los laterales para que los trozos no se pierdan por los lados
        if (self.x < 0 and self.vx < 0) or (self.x > self.ancho_ventana and self.vx > 0):
            self.vx = -self.vx
        self.angulo = (self.angulo + self.giro) % 360
        self.actualizar_imagen()

    def partir(self):
        """Punto 5: devuelve los trozos. grande -> 2 medianos, mediano -> 2 pequeños, pequeño -> nada."""
        tamano_hijo = HIJO.get(self.tamano)
        if tamano_hijo is None:
            return []
        trozos = []
        for i in range(TROZOS):
            lado = -1 if i % 2 == 0 else 1          # uno a la izquierda y otro a la derecha
            vx = self.vx + lado * random.uniform(1.5, 3)
            vy = max(1.5, self.vy * random.uniform(0.8, 1.2))
            trozos.append(Meteorito(self.ancho_ventana, tamano_hijo, color=self.color,
                                    centro=(self.x + lado * 10, self.y), velocidad=(vx, vy)))
        return trozos

    def draw(self, pantalla):
        pantalla.blit(self.image, self.rect)
