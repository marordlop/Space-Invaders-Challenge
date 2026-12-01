"""Reto 11: clase PowerUp en un archivo independiente (ahora con imágenes de Kenney)."""
import random
import recursos

# tipo -> imagen de Kenney (carpeta Power-ups)
TIPOS = {
    "velocidad": "powerupBlue_bolt.png",    # más velocidad durante unos segundos
    "vida": "pill_red.png",                 # recupera una vida
    "escudo": "powerupGreen_shield.png",    # invulnerable durante unos segundos
}


class PowerUp:
    def __init__(self, ancho_ventana, tipo=None):
        self.tipo = tipo or random.choice(list(TIPOS))
        escala = 1.4 if self.tipo == "vida" else 1.0   # la píldora es más pequeña
        self.image = recursos.imagen("Power-ups/" + TIPOS[self.tipo], escala)
        x = random.randint(0, ancho_ventana - self.image.get_width())
        self.rect = self.image.get_rect(topleft=(x, -self.image.get_height()))
        self.velocidad = 3

    def update(self):
        self.rect.y += self.velocidad

    def fuera_de_pantalla(self, alto_ventana):
        return self.rect.top > alto_ventana

    def draw(self, pantalla):
        pantalla.blit(self.image, self.rect)
