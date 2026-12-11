import random

import pygame

import ui
from config import ANCHO
from entidades.personajes_gfx import dibujar_personaje
from entidades.profesores.base import ProfesorBase
from escenarios import ESCENARIO_PABELLON_CENTRAL


COLOR_HISTORIA = (139, 90, 43)
DURACION_CHARLA = 300

FRASES_HISTORIA = (
    "¿Sabías que mis gatos Felipo y Falapo son descendientes de gatos egipcios?",
    "En 1821 los bandos oficiales se copiaban a mano antes de imprimirse...",
    "Ayer Felipo se durmió encima de mis apuntes del Virreinato...",
    "La imprenta de Gutenberg tardó décadas en llegar a América, joven...",
    "Falapo solo come si le explico la Revolución Industrial primero...",
)


class ProfesorHistoria(ProfesorBase):
    def __init__(self, escenario=None):
        self.escenario = escenario or ESCENARIO_PABELLON_CENTRAL
        piso_inicial = len(self.escenario.pisos_y) - 1
        min_x, max_x = self.escenario.limites_profesor_historia
        super().__init__(piso_inicial, min_x, max_x)
        self.x = random.randint(self.min_x, self.max_x)
        self.y = self.escenario.obtener_y_piso(self.piso)
        self.vx = random.choice((-1.2, 1.2))
        self.vel_escalera = 2.8
        self.en_escalera = False
        self.destino_piso = self.piso
        self.destino_y = self.y
        self.objetivo_escalera = None
        self.timer_patrulla = random.randint(120, 240)
        self.timer_charla = 0
        self.cooldown_inmunidad = 0
        self.frase_actual = ""
        self.fase_paso = 0.0
        self.direccion = 1 if self.vx >= 0 else -1

    def actualizar(self, contexto):
        jugador = contexto["jugador"]
        if self.cooldown_inmunidad > 0:
            self.cooldown_inmunidad -= 1

        if self.timer_charla > 0:
            self.direccion = 1 if jugador.x >= self.x else -1
            self.timer_charla -= 1
            if self.timer_charla == 0:
                self._terminar_charla(jugador)
            else:
                return

        if contexto["apagon_activo"]:
            return

        if self.en_escalera:
            self.fase_paso += 0.22
            self._subir_bajar()
            return

        self.fase_paso += 0.14
        self._patrullar(contexto)
        self.direccion = 1 if self.vx >= 0 else -1
        self._intentar_interceptar(contexto)

    def _subir_bajar(self):
        dy = self.destino_y - self.y
        if abs(dy) <= self.vel_escalera:
            self.y = self.destino_y
            self.piso = self.destino_piso
            self.en_escalera = False
            self.objetivo_escalera = None
            self.timer_patrulla = random.randint(120, 240)
            self.vx = random.choice((-1.2, 1.2))
        else:
            self.y += self.vel_escalera if dy > 0 else -self.vel_escalera

    def _escaleras_alcanzables(self, contexto):
        escaleras = {}
        escenario = contexto["escenario"]
        for piso_destino in range(len(escenario.pisos_y)):
            if piso_destino == self.piso:
                continue
            escalera = escenario.obtener_siguiente_escalera(
                self.piso,
                piso_destino,
                self.x,
            )
            if escalera is None or escenario.hay_bloqueo_entre(
                self.piso,
                self.x,
                escalera["x"],
                contexto["puerta_abierta"],
            ):
                continue
            escaleras[escalera["x"]] = (
                escalera["x"],
                escalera["piso_destino"],
            )
        return list(escaleras.values())

    def _patrullar(self, contexto):
        escenario = contexto["escenario"]
        if self.objetivo_escalera is not None:
            x_escalera, destino = self.objetivo_escalera
            dx = x_escalera - self.x
            if abs(dx) <= abs(self.vx):
                self.x = x_escalera
                self.en_escalera = True
                self.destino_piso = destino
                self.destino_y = escenario.obtener_y_piso(destino)
            else:
                self.x += abs(self.vx) if dx > 0 else -abs(self.vx)
            return

        min_x, max_x = self.min_x, self.max_x
        puerta = escenario.puerta_bloqueada
        if (
            puerta is not None
            and escenario.hay_bloqueo_entre(
                self.piso, min_x, max_x, contexto["puerta_abierta"]
            )
        ):
            margen = puerta.get("margen_entidad", 24)
            if self.x < puerta["x"]:
                max_x = min(max_x, puerta["x"] - margen)
            else:
                min_x = max(min_x, puerta["x"] + margen)

        self.x += self.vx
        en_extremo = False
        if self.x <= min_x:
            self.x = min_x
            self.vx = abs(self.vx)
            en_extremo = True
        elif self.x >= max_x:
            self.x = max_x
            self.vx = -abs(self.vx)
            en_extremo = True

        self.timer_patrulla -= 1
        if en_extremo or self.timer_patrulla <= 0:
            escaleras = self._escaleras_alcanzables(contexto)
            if escaleras:
                self.objetivo_escalera = random.choice(escaleras)
            else:
                self.timer_patrulla = random.randint(30, 60)

    def _intentar_interceptar(self, contexto):
        jugador = contexto["jugador"]
        if (
            contexto["estado_partida"] != "JUGANDO"
            or contexto["apagon_activo"]
            or self.en_escalera
            or jugador.en_escalera
            or jugador.retenido
            or jugador.timer_hablando > 0
            or jugador.timer_abriendo > 0
            or jugador.timer_actividad > 0
            or contexto.get("cd_inmunidad_global", 0) > 0
            or self.cooldown_inmunidad > 0
            or jugador.piso != self.piso
            or abs(jugador.x - self.x) >= 65
        ):
            return

        if contexto["escenario"].hay_bloqueo_entre(
            self.piso,
            self.x,
            jugador.x,
            contexto["puerta_abierta"],
        ):
            return

        self.timer_charla = DURACION_CHARLA
        self.frase_actual = random.choice(FRASES_HISTORIA)
        jugador.retenido = True
        sonidos = contexto.get("sonidos")
        if sonidos is not None:
            sonidos.reproducir("interaccion_profe")

    def _terminar_charla(self, jugador):
        jugador.retenido = False
        self.cooldown_inmunidad = 240

    def manejar_evento(self, evento, contexto=None):
        if (
            contexto is None
            or contexto["estado_partida"] != "JUGANDO"
            or contexto["apagon_activo"]
            or evento.type != pygame.KEYDOWN
            or evento.key != pygame.K_SPACE
            or self.timer_charla <= 0
        ):
            return

        self.timer_charla = max(0, self.timer_charla - 30)
        if self.timer_charla == 0:
            self._terminar_charla(contexto["jugador"])

    def _envolver_texto(self, texto, ancho_maximo):
        lineas = []
        linea = ""
        for palabra in texto.split():
            candidata = f"{linea} {palabra}".strip()
            if linea and ui.f_peq.size(candidata)[0] > ancho_maximo:
                lineas.append(linea)
                linea = palabra
            else:
                linea = candidata
        if linea:
            lineas.append(linea)
        return lineas

    def dibujar(self, surf, contexto):
        dibujar_personaje(
            surf,
            self.x,
            self.y,
            escala=0.98,
            direccion=self.direccion,
            fase_paso=0.0 if (contexto["apagon_activo"] or self.timer_charla > 0) else self.fase_paso,
            piel=(222, 178, 146),
            color_pelo=(26, 26, 28),
            estilo_pelo="copete_alto",
            color_camisa=(34, 36, 42),
            color_camisa_sec=(162, 172, 182),
            tipo_torso="saco",
            color_pantalon=(32, 34, 40),
            color_corbata=(102, 46, 54),
            expresion="hablando" if self.timer_charla > 0 else "normal",
            accesorio_mano="libro",
            rostro_frontal=True,
            factor_ancho=0.86,
        )

        if contexto["apagon_activo"]:
            texto = ui.f_peq.render("?!", True, (255, 220, 80))
            surf.blit(texto, (self.x - texto.get_width() // 2, self.y - 84))
        elif self.timer_charla > 0:
            lineas = self._envolver_texto(self.frase_actual, 510)
            restantes = f"{self.timer_charla / 60:.1f}s  [ESPACIO] Asentir rápido"
            lineas_renderizadas = [
                ui.f_peq.render(linea, True, (30, 40, 65))
                for linea in lineas + [restantes]
            ]
            ancho = max(texto.get_width() for texto in lineas_renderizadas) + 16
            alto = len(lineas_renderizadas) * 16 + 10
            centro_x = max(
                ancho // 2 + 5,
                min(ANCHO - ancho // 2 - 5, int(self.x)),
            )
            arriba = max(58, int(self.y) - 100 - alto)
            caja = pygame.Rect(centro_x - ancho // 2, arriba, ancho, alto)
            pygame.draw.rect(surf, (255, 255, 255), caja, border_radius=5)
            pygame.draw.rect(surf, COLOR_HISTORIA, caja, 2, border_radius=5)
            for indice, texto in enumerate(lineas_renderizadas):
                surf.blit(
                    texto,
                    (centro_x - texto.get_width() // 2, arriba + 5 + indice * 16),
                )
