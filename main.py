import os
import sys

import pygame

import recursos
from powerup import PowerUp
from fondo import Fondo
from meteorito import Meteorito, tamano_aleatorio, PUNTOS as PUNTOS_METEORITO
from enemigo import Enemigo, PUNTOS as PUNTOS_ENEMIGO
from disparo import disparo_jugador
from efectos import Explosion, TextoFlotante
from niveles import NIVELES, DURACION_NIVEL, cargar_desbloqueado, desbloquear

# ------------------------------------------------------------------
# Configuración
# ------------------------------------------------------------------
ANCHO, ALTO = 800, 600
FPS = 60
PANTALLA_RECT = pygame.Rect(0, 0, ANCHO, ALTO)

USAR_VIDAS = True            # True = reto 10 (vidas). False = retos 1-9 (un golpe y se acaba)
VIDAS_INICIALES = 3
INVULNERABLE_MS = 2000       # reto 10: 2 segundos tras un impacto

INTERVALO_MINIMO = 250       # reto 7: el intervalo inicial lo pone cada nivel (niveles.py)
REDUCCION_INTERVALO = 25     # ms menos...
PUNTOS_POR_PASO = 50         # ...cada 50 puntos

VEL_MIN, VEL_MAX = 2, 12     # reto 8
VEL_INICIAL = 5

POWERUP_CADA_MS = 10000      # reto 11
EFECTO_MS = 5000
BONUS_VELOCIDAD = 4

ESPERA_ENTRE_DISPAROS = 250  # punto 2: ms entre dos disparos del mismo jugador
PUNTOS_ESQUIVAR = 1          # un meteorito que sale por abajo (como en el juego original)
ESCALA_NAVE = 0.55           # las naves de Kenney miden ~100 px: se reducen

FICHERO_SCORES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scores.txt")

NEGRO = (20, 20, 30)
BLANCO = (240, 240, 240)
GRIS = (120, 120, 120)
ROJO = (220, 60, 60)
AZUL = (70, 130, 255)
VERDE = (80, 200, 120)
AMARILLO = (255, 215, 0)


# ------------------------------------------------------------------
# Clases
# ------------------------------------------------------------------
class Player:
    def __init__(self, centro, color, teclas, velocidad, nave, prefijo_dano, icono_vida, fuego, laser):
        self.inicio = centro
        self.color = color
        self.teclas = teclas  # (izquierda, derecha, arriba, abajo, (teclas de disparo))
        self.velocidad_inicial = velocidad
        # Sprites de Kenney
        self.image = recursos.imagen(nave, ESCALA_NAVE)
        self.mask = pygame.mask.from_surface(self.image)    # punto 4: silueta exacta de la nave
        self.grietas = [recursos.imagen(f"Damage/{prefijo_dano}_damage{i}.png", ESCALA_NAVE) for i in (1, 2)]
        self.icono_vida = recursos.imagen("UI/" + icono_vida, 0.7)
        self.fuego = [recursos.imagen("Effects/" + f, 0.8) for f in fuego]
        self.burbuja = recursos.imagen("Effects/shield1.png", ESCALA_NAVE * 0.95)
        self.laser = laser
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        """Vuelve a la posición inicial y recupera vidas/velocidad."""
        self.rect.center = self.inicio
        self.velocidad_base = self.velocidad_inicial
        self.vidas = VIDAS_INICIALES
        self.invulnerable_hasta = 0
        self.turbo_hasta = 0
        self.escudo_hasta = 0          # solo para dibujar la burbuja del escudo
        self.ultimo_disparo = -ESPERA_ENTRE_DISPAROS

    @property
    def vivo(self):
        return self.vidas > 0

    def velocidad(self, tiempo):
        extra = BONUS_VELOCIDAD if tiempo < self.turbo_hasta else 0
        return self.velocidad_base + extra

    def mover(self, teclas_pulsadas, tiempo):
        izq, der, arr, abj, _ = self.teclas
        v = self.velocidad(tiempo)
        if teclas_pulsadas[izq]:
            self.rect.x -= v
        if teclas_pulsadas[der]:
            self.rect.x += v
        if teclas_pulsadas[arr]:
            self.rect.y -= v
        if teclas_pulsadas[abj]:
            self.rect.y += v
        # Reto 1: no salir de la ventana por ningún lado
        self.rect.clamp_ip(PANTALLA_RECT)

    def disparar(self, teclas_pulsadas, tiempo):
        """Punto 2: si se mantiene la tecla de disparo y ya ha pasado la espera, devuelve un Disparo."""
        pulsada = any(teclas_pulsadas[t] for t in self.teclas[4])
        if pulsada and tiempo - self.ultimo_disparo >= ESPERA_ENTRE_DISPAROS:
            self.ultimo_disparo = tiempo
            return disparo_jugador(self.rect.centerx, self.rect.top, self.laser)
        return None

    def draw(self, pantalla, tiempo):
        if not self.vivo:
            return
        con_escudo = tiempo < self.escudo_hasta
        invulnerable = tiempo < self.invulnerable_hasta
        # Parpadeo mientras es invulnerable por un golpe (con escudo no parpadea)
        if not (invulnerable and not con_escudo and (tiempo // 100) % 2 == 0):
            # Fuego animado del motor (cambia de imagen cada 80 ms)
            llama = self.fuego[(pygame.time.get_ticks() // 80) % len(self.fuego)]
            pantalla.blit(llama, llama.get_rect(midtop=(self.rect.centerx, self.rect.bottom - 6)))
            pantalla.blit(self.image, self.rect)
            # Grietas de Kenney según las vidas perdidas
            perdidas = VIDAS_INICIALES - self.vidas
            if perdidas > 0:
                grieta = self.grietas[min(perdidas, len(self.grietas)) - 1]
                pantalla.blit(grieta, grieta.get_rect(center=self.rect.center))
        if con_escudo:
            pantalla.blit(self.burbuja, self.burbuja.get_rect(center=self.rect.center))


def colision(a, b):
    """Punto 4: colisión precisa. 1) prueba rápida con los rectángulos;
    2) solo si se tocan, se comparan las máscaras píxel a píxel."""
    return a.rect.colliderect(b.rect) and pygame.sprite.collide_mask(a, b) is not None


# ------------------------------------------------------------------
# Récords en fichero (reto 12)
# ------------------------------------------------------------------
def cargar_puntuaciones():
    puntuaciones = []
    if os.path.exists(FICHERO_SCORES):
        with open(FICHERO_SCORES, "r", encoding="utf-8") as f:
            for linea in f:
                try:
                    nombre, punt = linea.strip().rsplit(",", 1)
                    puntuaciones.append((nombre, int(punt)))
                except ValueError:
                    continue  # línea mal formada: se ignora
    puntuaciones.sort(key=lambda x: x[1], reverse=True)
    return puntuaciones


def guardar_puntuacion(nombre, puntuacion):
    with open(FICHERO_SCORES, "a", encoding="utf-8") as f:
        f.write(f"{nombre},{puntuacion}\n")


# ------------------------------------------------------------------
# Juego
# ------------------------------------------------------------------
class Juego:
    def __init__(self):
        # Punto 3: búfer pequeño para que el sonido salga sin retraso
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO))
        pygame.display.set_caption("Space Invaders Challenge")
        self.reloj = pygame.time.Clock()
        try:
            pygame.mixer.set_num_channels(16)   # muchos sonidos a la vez
        except pygame.error:
            pass                                # sin tarjeta de sonido: el juego sigue sin sonido
        self.f_peq = pygame.font.SysFont(None, 26)
        self.f_med = pygame.font.SysFont(None, 40)
        self.f_gra = pygame.font.SysFont(None, 90)
        self.f_titulo = recursos.fuente_kenney(44)
        self.f_nivel = recursos.fuente_kenney(20)

        self.record = 0                      # reto 9: solo vive mientras corre el programa
        self.top5 = cargar_puntuaciones()[:5]
        self.estado = "menu"                 # menu | jugando | fin
        self.salir = False

        # Opcional: niveles
        self.desbloqueado = cargar_desbloqueado()   # nivel más alto que se puede jugar
        self.seleccionado = self.desbloqueado       # nivel marcado en el menú
        self.nivel = 1
        self.aviso = ""
        self.aviso_hasta = 0

        self.fondo = Fondo(ANCHO, ALTO, NIVELES[0]["fondo"], NIVELES[0]["vel_fondo"])

        self.jugadores = [
            Player((220, ALTO - 50), AZUL, (pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s, (pygame.K_SPACE,)),
                   VEL_INICIAL, "playerShip1_blue.png", "playerShip1", "playerLife1_blue.png",
                   ["fire11.png", "fire14.png", "fire15.png"], "laserBlue01.png"),
            Player((580, ALTO - 50), VERDE, (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN,
                                             (pygame.K_RCTRL, pygame.K_RSHIFT)),
                   VEL_INICIAL, "playerShip3_green.png", "playerShip3", "playerLife3_green.png",
                   ["fire13.png", "fire16.png", "fire17.png"], "laserGreen11.png"),
        ]
        self.nueva_partida(1)

    # ---------------- estado de la partida ----------------
    def config(self):
        """Configuración del nivel actual (diccionario de niveles.py)."""
        return NIVELES[self.nivel - 1]

    def nueva_partida(self, nivel):
        """Reto 5: deja todo como al principio (menos el récord) en el nivel indicado."""
        self.nivel = nivel
        for p in self.jugadores:
            p.reset()
        self.meteoritos = []
        self.enemigos = []
        self.disparos = []           # láseres de los jugadores
        self.disparos_enemigos = []
        self.powerups = []
        self.efectos = []            # explosiones y textos flotantes
        self.puntuacion = 0
        self.tiempo = 0                      # ms de juego (no avanza en pausa ni en Game Over)
        self.ultimo_obstaculo = 0
        self.ultimo_enemigo = 0
        self.ultimo_powerup = 0
        self.pausa = False
        self.nombre = ""
        self.guardado = False
        self.completado = False
        self.fondo.cambiar(self.config()["fondo"], self.config()["vel_fondo"])

    def intervalo_aparicion(self):
        """Reto 7: -25 ms cada 50 puntos sobre el intervalo del nivel, nunca por debajo de 250 ms."""
        reduccion = (self.puntuacion // PUNTOS_POR_PASO) * REDUCCION_INTERVALO
        return max(INTERVALO_MINIMO, self.config()["intervalo"] - reduccion)

    def cambiar_velocidad(self, delta):
        """Reto 8: solo jugador 1, entre 2 y 12."""
        p1 = self.jugadores[0]
        p1.velocidad_base = max(VEL_MIN, min(VEL_MAX, p1.velocidad_base + delta))

    def sumar_puntos(self, puntos, centro=None):
        self.puntuacion += puntos
        self.record = max(self.record, self.puntuacion)   # reto 9
        if centro and puntos > PUNTOS_ESQUIVAR:
            self.efectos.append(TextoFlotante(f"+{puntos}", centro, self.f_peq))

    def explotar(self, centro, tam):
        """Explosión visual + sonido (punto 3)."""
        self.efectos.append(Explosion(centro, tam))
        recursos.sonar("explosion")

    def destruir_meteorito(self, m, puntos):
        """Punto 5: el meteorito se sustituye por sus trozos."""
        self.explotar(m.rect.center, m.rect.width)
        self.meteoritos.extend(m.partir())
        if puntos:
            self.sumar_puntos(puntos, m.rect.center)

    def golpear(self, p):
        """Retos 3 y 10: un jugador recibe un golpe. Devuelve True si el golpe cuenta."""
        if not p.vivo or self.tiempo < p.invulnerable_hasta:
            return False
        recursos.sonar("dano")                                # punto 3: sonido de daño
        if not USAR_VIDAS:
            self.terminar_partida(completado=False)
            return True
        p.vidas -= 1
        p.invulnerable_hasta = self.tiempo + INVULNERABLE_MS
        return True

    def terminar_partida(self, completado=False):
        if self.estado != "jugando":
            return
        self.estado = "fin"
        self.completado = completado
        self.record = max(self.record, self.puntuacion)
        if completado:
            self.desbloqueado = desbloquear(self.nivel + 1)   # opcional: se abre el siguiente
            recursos.sonar("nivel_completado")
        else:
            recursos.sonar("game_over")

    # ---------------- eventos ----------------
    def manejar_evento(self, e):
        if e.type == pygame.QUIT:
            self.salir = True
            return
        if e.type != pygame.KEYDOWN:
            return

        if self.estado == "menu":
            self.evento_menu(e)

        elif self.estado == "jugando":
            if e.key == pygame.K_ESCAPE:                      # reto 4
                self.pausa = not self.pausa
            elif self.pausa and e.key == pygame.K_m:          # desde la pausa, volver al menú
                self.estado = "menu"
                self.seleccionado = self.nivel
            elif not self.pausa:
                # KEYDOWN salta una vez por pulsación -> cambia la velocidad una sola vez
                if e.key in (pygame.K_PLUS, pygame.K_KP_PLUS) or e.unicode == "+":
                    self.cambiar_velocidad(1)
                elif e.key in (pygame.K_MINUS, pygame.K_KP_MINUS) or e.unicode == "-":
                    self.cambiar_velocidad(-1)

        elif self.estado == "fin":
            if not self.guardado:
                self.escribir_nombre(e)
            elif e.key == pygame.K_r:                         # reto 5: repetir el nivel
                self.nueva_partida(self.nivel)
                self.estado = "jugando"
            elif e.key == pygame.K_n and self.completado and self.nivel < len(NIVELES):
                self.nueva_partida(self.nivel + 1)            # siguiente nivel (recién desbloqueado)
                self.estado = "jugando"
            elif e.key == pygame.K_m:
                self.estado = "menu"
                self.seleccionado = self.desbloqueado

    def evento_menu(self, e):
        """Opcional: menú de selección de nivel. Solo se pueden empezar los desbloqueados."""
        if e.key == pygame.K_UP:
            self.seleccionado = max(1, self.seleccionado - 1)
        elif e.key == pygame.K_DOWN:
            self.seleccionado = min(len(NIVELES), self.seleccionado + 1)
        elif pygame.K_1 <= e.key <= pygame.K_4:
            self.seleccionado = e.key - pygame.K_0
        elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            if self.seleccionado <= self.desbloqueado:
                self.nueva_partida(self.seleccionado)
                self.estado = "jugando"
            else:
                recursos.sonar("bloqueado")
                self.aviso = f"Primero tienes que completar el nivel {self.seleccionado - 1}"
                self.aviso_hasta = pygame.time.get_ticks() + 2000
        elif e.key == pygame.K_ESCAPE:
            self.salir = True

    def escribir_nombre(self, e):
        """Reto 12: entrada de texto hecha con eventos de Pygame."""
        if e.key == pygame.K_RETURN:
            nombre = self.nombre.strip() or "ANON"
            guardar_puntuacion(nombre, self.puntuacion)
            self.top5 = cargar_puntuaciones()[:5]
            self.guardado = True
        elif e.key == pygame.K_BACKSPACE:
            self.nombre = self.nombre[:-1]
        elif e.unicode and e.unicode.isprintable() and e.unicode != "," and len(self.nombre) < 12:
            self.nombre += e.unicode

    # ---------------- lógica ----------------
    def actualizar(self, dt):
        if not (self.estado == "jugando" and self.pausa):
            self.fondo.update()                               # punto 7 (también en el menú)
        if self.estado != "jugando" or self.pausa:
            return  # reto 4 y 6: nada se mueve ni el tiempo avanza

        self.tiempo += dt                                     # reto 6
        cfg = self.config()
        teclas = pygame.key.get_pressed()
        for p in self.jugadores:
            if p.vivo:
                p.mover(teclas, self.tiempo)
                d = p.disparar(teclas, self.tiempo)           # punto 2
                if d:
                    self.disparos.append(d)
                    recursos.sonar("disparo")                 # punto 3

        # Aparición de meteoritos (reto 7: el intervalo depende de la puntuación)
        if self.tiempo - self.ultimo_obstaculo >= self.intervalo_aparicion():
            self.meteoritos.append(Meteorito(ANCHO, tamano_aleatorio(), cfg["vel_meteoritos"]))
            self.ultimo_obstaculo = self.tiempo

        # Aparición de naves enemigas (punto 6), como mucho max_enemigos a la vez
        if self.tiempo - self.ultimo_enemigo >= cfg["cada_enemigo"]:
            if len(self.enemigos) < cfg["max_enemigos"]:
                self.enemigos.append(Enemigo(ANCHO, cfg["espera_disparo"], self.tiempo))
            self.ultimo_enemigo = self.tiempo

        # Aparición de power-ups
        if self.tiempo - self.ultimo_powerup >= POWERUP_CADA_MS:
            self.powerups.append(PowerUp(ANCHO))
            self.ultimo_powerup = self.tiempo

        # Mover todo
        for d in self.disparos + self.disparos_enemigos:
            d.update()
        for m in self.meteoritos:
            m.update()
        objetivos = [p.rect.center for p in self.jugadores if p.vivo]
        for en in self.enemigos:
            d = en.update(self.tiempo, objetivos)
            if d:
                self.disparos_enemigos.append(d)

        # Disparos de los jugadores contra meteoritos y enemigos (punto 2)
        for d in self.disparos[:]:
            acierto = False
            for m in self.meteoritos[:]:
                if colision(d, m):
                    self.meteoritos.remove(m)
                    self.destruir_meteorito(m, PUNTOS_METEORITO[m.tamano])   # puntos extra
                    acierto = True
                    break
            if not acierto:
                for en in self.enemigos[:]:
                    if colision(d, en):
                        acierto = True
                        if en.recibir_disparo(self.tiempo):
                            self.enemigos.remove(en)
                            self.explotar(en.rect.center, en.rect.width + 20)
                            self.sumar_puntos(PUNTOS_ENEMIGO, en.rect.center)
                        break
            if acierto:
                self.disparos.remove(d)
        self.disparos = [d for d in self.disparos if not d.fuera_de_pantalla(PANTALLA_RECT)]

        # Meteoritos: puntuar los que se esquivan
        for m in self.meteoritos[:]:
            if m.rect.top > ALTO:
                self.meteoritos.remove(m)
                self.sumar_puntos(PUNTOS_ESQUIVAR)

        # Colisiones con los jugadores (retos 3 y 10, punto 6)
        for m in self.meteoritos[:]:
            for p in self.jugadores:
                if p.vivo and colision(p, m) and self.golpear(p):
                    self.meteoritos.remove(m)
                    self.destruir_meteorito(m, 0)    # también se parte, pero sin puntos
                    break
        for d in self.disparos_enemigos[:]:
            for p in self.jugadores:
                if p.vivo and colision(p, d):
                    self.golpear(p)                  # con escudo no hace daño, pero el láser desaparece
                    self.disparos_enemigos.remove(d)
                    break
        self.disparos_enemigos = [d for d in self.disparos_enemigos if not d.fuera_de_pantalla(PANTALLA_RECT)]
        for en in self.enemigos[:]:
            for p in self.jugadores:
                if p.vivo and colision(p, en) and self.golpear(p):
                    self.enemigos.remove(en)
                    self.explotar(en.rect.center, en.rect.width + 20)
                    break

        if self.estado != "jugando":   # USAR_VIDAS = False: un golpe ha terminado la partida
            return
        if USAR_VIDAS and not any(p.vivo for p in self.jugadores):
            self.terminar_partida(completado=False)
            return
        # Opcional: aguantar 1 min 30 s completa el nivel
        if self.tiempo >= DURACION_NIVEL:
            self.terminar_partida(completado=True)
            return

        # Power-ups: mover, recoger, caducar
        for pu in self.powerups[:]:
            pu.update()
            if pu.fuera_de_pantalla(ALTO):
                self.powerups.remove(pu)
                continue
            for p in self.jugadores:
                if p.vivo and p.rect.colliderect(pu.rect):
                    self.aplicar_powerup(p, pu)
                    self.powerups.remove(pu)
                    break

        # Explosiones y textos flotantes
        for ef in self.efectos:
            ef.update()
        self.efectos = [ef for ef in self.efectos if not ef.terminado()]

    def aplicar_powerup(self, jugador, pu):
        recursos.sonar("powerup")
        if pu.tipo == "velocidad":
            jugador.turbo_hasta = self.tiempo + EFECTO_MS      # caduca solo al pasar ese instante
        elif pu.tipo == "vida":
            jugador.vidas = min(VIDAS_INICIALES, jugador.vidas + 1)
        elif pu.tipo == "escudo":
            jugador.invulnerable_hasta = max(jugador.invulnerable_hasta, self.tiempo + EFECTO_MS)
            jugador.escudo_hasta = self.tiempo + EFECTO_MS

    # ---------------- dibujo ----------------
    def texto(self, txt, fuente, color, **pos):
        surf = fuente.render(txt, True, color)
        self.pantalla.blit(surf, surf.get_rect(**pos))

    def capa_oscura(self, alfa=170):
        capa = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        capa.fill((0, 0, 0, alfa))
        self.pantalla.blit(capa, (0, 0))

    def dibujar_top5(self, y_inicial):
        self.texto("TOP 5", self.f_med, ROJO, midtop=(ANCHO // 2, y_inicial))
        if not self.top5:
            self.texto("Todavía no hay puntuaciones", self.f_peq, BLANCO, midtop=(ANCHO // 2, y_inicial + 36))
        for i, (nombre, punt) in enumerate(self.top5):
            self.texto(f"{i + 1}. {nombre} - {punt}", self.f_peq, BLANCO, midtop=(ANCHO // 2, y_inicial + 36 + i * 24))

    def dibujar_menu(self):
        self.capa_oscura(110)
        self.texto("SPACE INVADERS", self.f_titulo, BLANCO, center=(ANCHO // 2, 60))
        self.texto("Elige nivel con las flechas (o 1-4) y pulsa ENTER", self.f_peq, BLANCO, center=(ANCHO // 2, 110))
        for i, n in enumerate(NIVELES):
            numero = i + 1
            caja = pygame.Rect(0, 0, 440, 36)
            caja.center = (ANCHO // 2, 155 + i * 42)
            bloqueado = numero > self.desbloqueado
            if numero == self.seleccionado:
                pygame.draw.rect(self.pantalla, (60, 60, 120), caja, border_radius=8)
                pygame.draw.rect(self.pantalla, AMARILLO, caja, 2, border_radius=8)
            else:
                pygame.draw.rect(self.pantalla, (30, 30, 50), caja, border_radius=8)
            etiqueta = f"{numero}. {n['nombre']}" + ("  [BLOQUEADO]" if bloqueado else "")
            self.texto(etiqueta, self.f_nivel, GRIS if bloqueado else BLANCO, center=caja.center)
        if pygame.time.get_ticks() < self.aviso_hasta:
            self.texto(self.aviso, self.f_peq, ROJO, center=(ANCHO // 2, 318))
        self.dibujar_top5(335)
        self.texto("J1: WASD + ESPACIO   |   J2: flechas + CTRL o SHIFT derecho", self.f_peq, BLANCO,
                   center=(ANCHO // 2, 515))
        self.texto("+/-: velocidad J1   |   ESC: pausa", self.f_peq, BLANCO, center=(ANCHO // 2, 540))
        self.texto("Aguanta 1:30 para completar un nivel", self.f_peq, VERDE, center=(ANCHO // 2, 572))

    def dibujar_hud(self):
        p1, p2 = self.jugadores
        self.texto(f"Puntos: {self.puntuacion}", self.f_peq, BLANCO, topleft=(10, 10))
        self.texto(f"Récord: {self.record}", self.f_peq, BLANCO, topleft=(10, 34))
        self.texto(f"Tiempo: {self.tiempo / 1000:.1f} s", self.f_peq, BLANCO, topleft=(10, 58))
        self.texto(f"Vel J1: {p1.velocidad_base}", self.f_peq, BLANCO, topleft=(10, 82))

        # Nivel y cuenta atrás desde 1:30 con barra de progreso
        restante = max(0, DURACION_NIVEL - self.tiempo) // 1000
        self.texto(f"Nivel {self.nivel}: {self.config()['nombre']}", self.f_peq, (200, 200, 255), midtop=(ANCHO // 2, 8))
        self.texto(f"{restante // 60}:{restante % 60:02d}", self.f_med, BLANCO, midtop=(ANCHO // 2, 28))
        barra = pygame.Rect(ANCHO // 2 - 100, 58, 200, 6)
        pygame.draw.rect(self.pantalla, (80, 80, 80), barra)
        lleno = barra.copy()
        lleno.width = int(barra.width * min(1, self.tiempo / DURACION_NIVEL))
        pygame.draw.rect(self.pantalla, VERDE, lleno)

        # Vidas con los iconos de Kenney
        if USAR_VIDAS:
            for fila, (nombre, p) in enumerate((("J1", p1), ("J2", p2))):
                y = 10 + fila * 30
                x = ANCHO - 10
                for _ in range(p.vidas):
                    x -= p.icono_vida.get_width() + 4
                    self.pantalla.blit(p.icono_vida, (x, y))
                self.texto(nombre, self.f_peq, p.color, topright=(x - 6, y + 4))
        y = 74
        for nombre, p in (("J1", p1), ("J2", p2)):
            if self.tiempo < p.turbo_hasta:
                seg = (p.turbo_hasta - self.tiempo) / 1000
                self.texto(f"{nombre} turbo {seg:.1f}s", self.f_peq, (0, 200, 255), topright=(ANCHO - 10, y))
                y += 24

    def dibujar(self):
        self.pantalla.fill(NEGRO)
        self.fondo.draw(self.pantalla)                        # puntos 1 y 7

        if self.estado == "menu":
            self.dibujar_menu()
            pygame.display.flip()
            return

        for pu in self.powerups:
            pu.draw(self.pantalla)
        for m in self.meteoritos:
            m.draw(self.pantalla)
        for en in self.enemigos:
            en.draw(self.pantalla, self.tiempo)
        for d in self.disparos + self.disparos_enemigos:
            d.draw(self.pantalla)
        for p in self.jugadores:
            p.draw(self.pantalla, self.tiempo)
        for ef in self.efectos:
            ef.draw(self.pantalla)
        self.dibujar_hud()

        if self.pausa:
            self.capa_oscura(120)
            self.texto("PAUSE", self.f_gra, BLANCO, center=(ANCHO // 2, ALTO // 2))
            self.texto("ESC: continuar   M: menú", self.f_peq, BLANCO, center=(ANCHO // 2, ALTO // 2 + 55))

        if self.estado == "fin":
            self.capa_oscura()
            if self.completado:
                self.texto("NIVEL COMPLETADO", self.f_titulo, VERDE, center=(ANCHO // 2, 110))
            else:
                self.texto("GAME OVER", self.f_gra, ROJO, center=(ANCHO // 2, 110))
            self.texto(f"Puntos: {self.puntuacion}   Récord: {self.record}   Tiempo: {self.tiempo / 1000:.1f} s",
                       self.f_peq, BLANCO, center=(ANCHO // 2, 170))
            if not self.guardado:
                self.texto("Escribe tu nombre y pulsa ENTER:", self.f_med, BLANCO, center=(ANCHO // 2, 240))
                caja = pygame.Rect(0, 0, 300, 44)
                caja.center = (ANCHO // 2, 295)
                pygame.draw.rect(self.pantalla, BLANCO, caja, 2)
                self.texto(self.nombre, self.f_med, BLANCO, center=caja.center)
            else:
                self.dibujar_top5(220)
                if self.completado and self.nivel == len(NIVELES):
                    self.texto("¡Has completado todos los niveles!", self.f_med, AMARILLO, center=(ANCHO // 2, 440))
                opciones = "R: repetir   M: menú"
                if self.completado and self.nivel < len(NIVELES):
                    opciones = "N: siguiente nivel   " + opciones
                self.texto(opciones, self.f_med, VERDE, center=(ANCHO // 2, 500))

        pygame.display.flip()

    # ---------------- bucle principal ----------------
    def run(self):
        while not self.salir:
            dt = self.reloj.tick(FPS)
            for e in pygame.event.get():
                self.manejar_evento(e)
            self.actualizar(dt)
            self.dibujar()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Juego().run()
