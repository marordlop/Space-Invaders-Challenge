

https://github.com/user-attachments/assets/e4a2b455-95a6-49fc-a95d-e3159de0131d


# Space Invaders Challenge (Pygame + Kenney)

Juego de dos jugadores convertido en un **shooter espacial** con los gráficos y sonidos del pack **Kenney Space Shooter Remastered**: las naves disparan, los meteoritos giran y se parten, hay naves enemigas que disparan, el fondo se mueve y hay **4 niveles** que se desbloquean uno a uno.

- **Jugador 1 (izquierda, azul):** W A S D para moverse · **ESPACIO** para disparar
- **Jugador 2 (derecha, verde):** flechas para moverse · **CTRL derecho** o **SHIFT derecho** para disparar
- **Menú:** flechas ↑/↓ (o teclas 1-4) para elegir nivel y ENTER para empezar
- **ESC:** pausa (en pausa, **M** vuelve al menú) · **+ / -:** velocidad del jugador 1
- **Al terminar:** escribir el nombre + ENTER, y después **R** repetir nivel · **N** siguiente nivel · **M** menú

Ejecutar: `pip install pygame` y después `python main.py`.

## Archivos

| Archivo | Contenido |
|---|---|
| `main.py` | Clases `Player` y `Juego` (bucle principal, colisiones, HUD y menú) y funciones de `scores.txt` |
| `powerup.py` | Clase `PowerUp` (reto 11), ahora con imágenes de Kenney |
| `recursos.py` | Carga de imágenes, sonidos y fuente de Kenney (con caché) |
| `fondo.py` | Clase `Fondo`: fondo en movimiento con estrellas (puntos 1 y 7) |
| `disparo.py` | Clase `Disparo`: láseres de jugadores y enemigos (puntos 2 y 6) |
| `meteorito.py` | Clase `Meteorito`: giro, colisión precisa y división (puntos 4 y 5). Sustituye a `Obstacle` |
| `enemigo.py` | Clase `Enemigo`: naves enemigas que disparan (punto 6) |
| `efectos.py` | `Explosion` y `TextoFlotante` (los "+20" que suben) |
| `niveles.py` | Los 4 niveles y el guardado del progreso en `progreso.txt` |
| `assets/` | Recursos de Kenney (`images/`, `sounds/`, `fonts/`) y su licencia |
| `scores.txt`, `progreso.txt` | Se crean solos al guardar la primera puntuación y al completar el primer nivel |

## Recursos de Kenney

Del pack `kenney_space-shooter-remastered` he copiado a `assets/` solo lo que usa el juego:

| Recurso de Kenney | Uso |
|---|---|
| `Backgrounds/*.png` | Fondo de cada nivel |
| `playerShip1_blue.png`, `playerShip3_green.png` | Nave del jugador 1 (azul) y del jugador 2 (verde) |
| `Damage/playerShipX_damage1-2.png` | Grietas que aparecen en la nave al perder vidas |
| `Effects/fire*.png` | Fuego animado del motor |
| `Effects/shield1.png` | Burbuja del power-up de escudo |
| `Effects/star1.png` | Destello de las explosiones |
| `Enemies/*.png` | Naves enemigas (modelo y color al azar) |
| `Lasers/laserBlue01`, `laserGreen11`, `laserRed01` | Disparos del J1 (azul), del J2 (verde) y de los enemigos (rojo) |
| `Meteors/*.png` | Meteoritos marrones y grises, grandes, medianos y pequeños |
| `Power-ups/*.png` | Rayo (velocidad), píldora (vida) y escudo |
| `UI/playerLife*.png` | Iconos de vidas del HUD |
| `Bonus/*.ogg` | Efectos de sonido |
| `Bonus/kenvector_future.ttf` | Fuente de los títulos |

El pack no trae ningún sonido de explosión, así que `assets/sounds/explosion.wav` lo he generado yo con un pequeño script de Python (ruido filtrado que se apaga poco a poco más un "boom" grave).

`recursos.py` carga cada imagen la primera vez que se pide (`recursos.imagen(nombre, escala)`) y la guarda en un diccionario. Así, crear cientos de meteoritos o disparos no lee el disco cada vez. Si el ordenador no tiene tarjeta de sonido, `recursos.sonar()` usa un sonido "mudo" y el juego funciona igual.

## Idea general del código

- `Juego.run()` repite en cada fotograma: leer eventos → `actualizar(dt)` → `dibujar()`.
- El juego tiene un **estado**: `menu`, `jugando` o `fin`.
- Todos los temporizadores (aparición de meteoritos, enemigos y power-ups, invulnerabilidad, disparos, duración del nivel) usan `self.tiempo`, un contador en milisegundos que **solo avanza mientras se juega y no hay pausa**.
- La constante `USAR_VIDAS` sigue funcionando: con `False`, cualquier golpe (meteorito, láser o nave enemiga) termina la partida.
- Todos los golpes a un jugador pasan por `Juego.golpear(p)`, que reproduce el sonido de daño y resta una vida (o termina la partida si `USAR_VIDAS = False`).

---

## Puntos de la actividad

### 1. Background de juego
**Qué hace:** en lugar del color liso, el fondo es una imagen de la carpeta `Backgrounds` de Kenney. Cada nivel tiene un fondo distinto (`darkPurple`, `blue`, `purple` y `black`).
**Cómo:** las imágenes de Kenney son baldosas de 256×256 px, más pequeñas que la ventana (800×600). `Fondo.draw()` repite la imagen en filas y columnas con dos bucles hasta cubrir toda la ventana (*tiling*). El fondo de cada nivel está en `niveles.py` y se pone con `self.fondo.cambiar(...)` en `nueva_partida()`.

### 2. El jugador dispara y destruir un meteorito da puntos extra
**Qué hace:** cada jugador dispara láseres (ESPACIO el J1, CTRL o SHIFT derecho el J2). Si un láser toca un meteorito, este explota y se ganan puntos extra según su tamaño: **20** (grande), **10** (mediano) y **5** (pequeño). Destruir una nave enemiga da **50**. Los puntos aparecen flotando ("+20") donde estaba el objeto. Esquivar un meteorito sigue dando 1 punto, como en el juego original.
**Cómo:**
- `Player.disparar()` mira con `get_pressed()` si la tecla de disparo está pulsada y si han pasado `ESPERA_ENTRE_DISPAROS` (250 ms) desde el último disparo. Si es así, devuelve un `Disparo` que sale de la punta de la nave. Esa espera permite mantener la tecla pulsada sin lanzar 60 disparos por segundo.
- Los disparos se guardan en `self.disparos`, suben cada fotograma y se borran al salir de la pantalla.
- En `actualizar()` cada disparo se compara con cada meteorito. Si chocan, se borran los dos y `destruir_meteorito(m, PUNTOS_METEORITO[m.tamano])` suma los puntos (diccionario `PUNTOS` de `meteorito.py`) y crea la explosión y el texto flotante.

### 3. Sonidos: disparo, explosión del meteorito y daño
**Qué hace:** suena un láser al disparar, una explosión al destruir un meteorito o una nave, y un sonido de daño cuando un jugador recibe un golpe. También hay sonidos para el disparo enemigo, los power-ups, nivel completado, Game Over y nivel bloqueado.
**Cómo:** el diccionario `SONIDOS` de `recursos.py` relaciona cada evento con su archivo:

| Evento | Archivo |
|---|---|
| Disparo del jugador | `sfx_laser1.ogg` (Kenney) |
| Explosión | `explosion.wav` (generado) |
| Daño | `sfx_shieldDown.ogg` (Kenney) |
| Disparo enemigo | `sfx_laser2.ogg` (Kenney) |
| Power-up | `sfx_shieldUp.ogg` (Kenney) |
| Nivel completado | `sfx_twoTone.ogg` (Kenney) |
| Game Over | `sfx_lose.ogg` (Kenney) |
| Nivel bloqueado | `sfx_zap.ogg` (Kenney) |

Antes de `pygame.init()` se llama a `pygame.mixer.pre_init(44100, -16, 2, 512)`: un búfer pequeño hace que el sonido salga sin retraso. Con `set_num_channels(16)` pueden sonar muchos efectos a la vez. Para reproducir un sonido basta con `recursos.sonar("disparo")`. El sonido de daño está en `golpear()`, así que solo suena cuando el golpe cuenta de verdad (no si el jugador es invulnerable).

### 4. Meteoritos que giran y colisiones precisas
**Qué hace:** cada meteorito empieza con un ángulo al azar y gira a su propia velocidad y en su propio sentido. Los choques solo cuentan cuando se tocan píxeles visibles, no las esquinas transparentes de las imágenes.
**Cómo:**
- **Giro:** cada `Meteorito` guarda su imagen original y un ángulo. En cada fotograma suma `self.giro` al ángulo y llama a `actualizar_imagen()`, que hace `pygame.transform.rotate(self.original, self.angulo)`. Siempre se gira la imagen **original**: si se girara la ya girada, se deformaría y crecería en cada fotograma.
- Una imagen girada es más grande que la original (ocupa la diagonal), así que el `rect` se recalcula centrado en el mismo punto (`get_rect(center=...)`). Si no, el meteorito "temblaría".
- **Colisión precisa:** jugadores, meteoritos, enemigos y láseres tienen una **máscara** (`pygame.mask.from_surface(imagen)`) con los píxeles que son visibles. La del meteorito se recalcula después de girarlo, porque cambia de forma. La función `colision(a, b)` de `main.py` hace dos pasos:
  1. `a.rect.colliderect(b.rect)`: prueba rápida con los rectángulos.
  2. Solo si se tocan, `pygame.sprite.collide_mask(a, b)` compara las máscaras píxel a píxel.

  Así es preciso y rápido, porque la comparación de máscaras (más lenta) solo se hace cuando los objetos están cerca.

### 5. Meteoritos que se parten
**Qué hace:** un meteorito **grande** se parte en 2 **medianos** y uno **mediano** en 2 **pequeños**. Los pequeños desaparecen. Los trozos salen uno hacia cada lado y siguen girando.
**Cómo:** `Meteorito.partir()` mira en `HIJO = {"grande": "mediano", "mediano": "pequeno"}` en qué tamaño se divide. Si no tiene hijo (es pequeño), devuelve una lista vacía. Si no, crea `TROZOS` (2) meteoritos nuevos que:
- tienen el mismo color (marrón o gris),
- empiezan donde estaba el padre,
- tienen la velocidad horizontal del padre más un empujón a la izquierda o a la derecha.

`destruir_meteorito()` añade los trozos a `self.meteoritos`. Para que no se pierdan por los lados, los meteoritos rebotan en las paredes laterales. Un meteorito que choca con un jugador también se parte, pero sin dar puntos.

### 6. Naves enemigas que disparan
**Qué hace:** cada cierto tiempo aparece una nave enemiga de Kenney (modelo y color al azar). Baja hasta una altura aleatoria, se mueve de lado a lado con una pequeña ondulación y dispara láseres rojos **apuntando** a un jugador. Aguanta 3 disparos (parpadea en blanco con cada uno) y destruirla da 50 puntos. Si choca con un jugador, le quita una vida y explota.
**Cómo:**
- `Enemigo.update(tiempo, objetivos)` primero baja hasta `y_objetivo` y después se mueve en horizontal, rebotando en los bordes. La ondulación se hace con `math.sin(tiempo / 400)`.
- Cada enemigo guarda `proximo_disparo`. Cuando llega ese momento, elige un jugador vivo al azar y llama a `disparo_enemigo()` (en `disparo.py`), que calcula la dirección hacia él (vector normalizado × velocidad) y gira la imagen del láser para que apunte hacia donde va. La velocidad vertical tiene un mínimo para que el enemigo nunca dispare hacia atrás.
- Cada cuánto aparecen (`cada_enemigo`), cuántos puede haber a la vez (`max_enemigos`) y cada cuánto disparan (`espera_disparo`) dependen del nivel.
- Los láseres enemigos van en una lista aparte (`self.disparos_enemigos`) y al tocar a un jugador llaman a `golpear()`.
- El destello blanco es `mask.to_surface()`, que crea una silueta blanca de la nave a partir de su máscara.

### 7. Fondo en movimiento
**Qué hace:** el fondo baja continuamente, dando la sensación de que las naves avanzan. Por encima hay estrellas en tres capas que se mueven a distinta velocidad (efecto *parallax*). El fondo también se mueve en el menú y se para en la pausa.
**Cómo:**
- `Fondo` tiene un `desplazamiento` al que suma `velocidad` en cada fotograma. Con `% alto_baldosa` vuelve a 0 cuando ha bajado una baldosa entera; como todas son iguales, el salto no se nota y el movimiento es infinito.
- Se empieza a dibujar una baldosa por encima de la ventana para que arriba nunca quede un hueco.
- Cada estrella tiene una capa (1, 2 o 3). Cuanto mayor es la capa, más grande, brillante y rápida es: las lejanas van despacio y las cercanas deprisa, lo que da profundidad. Al salir por abajo, la estrella vuelve a aparecer arriba en una `x` al azar.
- La velocidad del fondo (`vel_fondo`) aumenta en cada nivel.

---

## Puntos opcionales

### Crear 4 niveles
**Qué hace:** hay cuatro niveles, cada uno más difícil que el anterior:

| Nivel | Fondo | Meteoritos | Enemigos |
|---|---|---|---|
| 1. Cinturón de asteroides | darkPurple | cada 1000 ms, lentos | 1 como máximo, cada 15 s |
| 2. Nebulosa azul | blue | cada 850 ms | hasta 2, cada 11 s |
| 3. Territorio enemigo | purple | cada 700 ms | hasta 3, cada 8 s |
| 4. Espacio profundo | black | cada 550 ms, rápidos | hasta 4, cada 5,5 s, disparan más |

**Cómo:** en `niveles.py` la lista `NIVELES` tiene un diccionario por nivel con su nombre, fondo, velocidad del fondo, intervalo y velocidad de los meteoritos, y frecuencia, número máximo y cadencia de los enemigos. El juego no tiene ningún valor de nivel escrito a mano: siempre lee `self.config()`, que devuelve `NIVELES[self.nivel - 1]`. Para añadir un quinto nivel basta con añadir otro diccionario.

### Terminar un nivel si me mantengo 1 min 30 s
**Qué hace:** arriba en el centro hay una cuenta atrás desde **1:30** y una barra de progreso verde. Si llega a 0 y queda algún jugador vivo, aparece **NIVEL COMPLETADO** y suena el sonido de victoria.
**Cómo:** `DURACION_NIVEL = 90_000` (ms) en `niveles.py`. Se usa `self.tiempo`, que no avanza en pausa. Al final de `actualizar()`, si quedan jugadores vivos y `self.tiempo >= DURACION_NIVEL`, se llama a `terminar_partida(completado=True)`. El tiempo restante es `(DURACION_NIVEL - self.tiempo) // 1000`, que se muestra como `minutos:segundos`.

### Menú inicial para seleccionar nivel
**Qué hace:** al arrancar aparece un menú con los 4 niveles, el TOP 5 y los controles. Se elige con ↑/↓ (o 1-4) y se empieza con ENTER. Los niveles bloqueados salen en gris con `[BLOQUEADO]`.
**Cómo:** el estado `menu` usa `self.seleccionado`. `evento_menu()` lo cambia con las flechas (siempre entre 1 y 4) y `dibujar_menu()` dibuja un recuadro por nivel, con borde amarillo en el seleccionado. ENTER llama a `nueva_partida(self.seleccionado)`, que prepara la partida con la configuración y el fondo de ese nivel.

### Solo se puede ir al nivel siguiente si se ha terminado el anterior
**Qué hace:** al principio solo está abierto el nivel 1. Al completar un nivel se desbloquea el siguiente, y se puede ir a él directamente con N. Si se intenta empezar un nivel bloqueado, suena un "zap" y aparece *"Primero tienes que completar el nivel X"*. El progreso se guarda, así que se mantiene al cerrar el juego.
**Cómo:** `niveles.py` guarda en `progreso.txt` un solo número: el nivel más alto desbloqueado.
- `cargar_desbloqueado()` lo lee al arrancar (si no existe el fichero, vale 1).
- `desbloquear(nivel)` solo lo cambia si el nuevo nivel es mayor; así, repetir un nivel antiguo nunca bloquea nada.
- `terminar_partida(completado=True)` llama a `desbloquear(self.nivel + 1)`.
- En el menú, ENTER solo empieza la partida si `self.seleccionado <= self.desbloqueado`.

Para volver a bloquear los niveles basta con borrar `progreso.txt`.

---

## Retos anteriores (se mantienen)

| Reto | Cómo queda ahora |
|---|---|
| 1. Límites de pantalla | `self.rect.clamp_ip(PANTALLA_RECT)` en `Player.mover()` |
| 2. Tamaños aleatorios | Los meteoritos tienen tres tamaños (con probabilidades en `PROBABILIDAD`) y una escala al azar de 0,9, 1 o 1,1; siempre nacen enteros dentro del ancho |
| 3. Colisión del segundo jugador | Todas las colisiones recorren `self.jugadores` |
| 4. Pausa | ESC; en pausa no se mueve nada, ni el fondo. M vuelve al menú |
| 5. Reiniciar | R tras la partida llama a `nueva_partida(self.nivel)` |
| 6. Tiempo de supervivencia | Se sigue mostrando `Tiempo: x s`, y además la cuenta atrás del nivel |
| 7. Dificultad progresiva | Dentro de cada nivel, cada 50 puntos los meteoritos salen 25 ms antes (mínimo 250 ms). Se ha ajustado porque ahora la puntuación sube mucho más rápido al disparar |
| 8. Cambiar velocidad | `+` / `-` con `KEYDOWN`, entre 2 y 12, solo el J1 |
| 9. Récord | `self.record`, que no se reinicia en `nueva_partida()` |
| 10. Vidas | 3 vidas con iconos de Kenney, 2 s de invulnerabilidad con parpadeo y grietas en la nave según las vidas perdidas |
| 11. Power-ups | Velocidad (rayo azul), vida (píldora roja) y escudo (burbuja de Kenney alrededor de la nave) |
| 12. Guardar récords | Al terminar (Game Over o nivel completado) se pide el nombre y se guarda como `nombre,puntuacion` en `scores.txt` |

## Créditos

Gráficos, sonidos y fuente: **Space Shooter Remastered** de [Kenney](https://kenney.nl) (licencia CC0, ver `assets/LICENSE-kenney.txt`).
