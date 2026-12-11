import random

import pygame

import ui
from config import (
    ALTO, ANCHO, COLOR_TINTA, FPS, MAX_FALTAS,
)
from entidades.personajes_gfx import dibujar_personaje
from entidades.profesores.base import ProfesorBase
from escenarios import ESCENARIO_PABELLON_CENTRAL


COLOR_POKEMON = (210, 45, 45)
COLOR_BLANCO = (255, 255, 255)
COLOR_CURSOR = (45, 75, 190)

CONFIGURACION_FASES = {
    1: (0.35, 0.015),
    2: (0.25, 0.019),
    3: (0.17, 0.023),
}


class ProfesorPokemon(ProfesorBase):
    fase_actualizacion = "antes_camara"

    def __init__(
        self,
        piso=None,
        min_x=None,
        max_x=None,
        escenario=None,
    ):
        self.escenario = escenario or ESCENARIO_PABELLON_CENTRAL
        if piso is None:
            piso = len(self.escenario.pisos_y) - 1
        limite_min, limite_max = self.escenario.limites_profesor_historia
        if min_x is None:
            min_x = limite_min
        if max_x is None:
            max_x = limite_max
        super().__init__(piso, min_x, max_x)
        self.x = (min_x + max_x) // 2
        self.y = self.escenario.obtener_y_piso(piso)
        self.vx = random.choice((-1.4, 1.4))
        self.estado = "PATRULLA"
        self.timer_persecucion = 0
        self.cd_aturdido = 0
        self.en_escalera = False
        self.destino_piso = piso
        self.destino_y = self.y
        self.en_minijuego = False
        self.fase_actual = 1
        self.cursor = 0.0
        self.direccion_cursor = 1
        self.ancho_zona = CONFIGURACION_FASES[1][0]
        self.velocidad_cursor = CONFIGURACION_FASES[1][1]
        self.fase_paso = 0.0
        self.direccion = 1 if self.vx >= 0 else -1

    def actualizar(self, contexto):
        if self.en_minijuego:
            self._mover_cursor()
            return
        if contexto.get("minijuego_activo", False):
            return

        cooldown_activo = self.cd_aturdido > 0
        if cooldown_activo:
            self.cd_aturdido -= 1

        if contexto["apagon_activo"]:
            if self.estado == "PERSECUCION":
                self.estado = "PATRULLA"
                self.timer_persecucion = 0
            return

        persecucion_terminada = False
        if self.estado == "PERSECUCION":
            self.timer_persecucion -= 1
            if self.timer_persecucion <= 0:
                self.timer_persecucion = 0
                self.estado = "PATRULLA"
                persecucion_terminada = True

        if self.en_escalera:
            self._mover_escalera()
            return

        jugador = contexto["jugador"]
        if self.estado == "PATRULLA":
            self._patrullar(contexto)
            if (
                not persecucion_terminada
                and not cooldown_activo
                and self._puede_detectar(jugador, contexto)
                and abs(jugador.x - self.x) < 260
            ):
                self.estado = "PERSECUCION"
                self.timer_persecucion = 8 * FPS
                sonidos = contexto.get("sonidos")
                if sonidos is not None:
                    sonidos.reproducir("pokemon_persecucion")
            return

        self._perseguir(jugador, contexto)
        if (
            self.estado == "PERSECUCION"
            and jugador.piso == self.piso
            and not jugador.en_escalera
            and not contexto.get("minijuego_activo", False)
            and contexto.get("cd_inmunidad_global", 0) == 0
            and not self._puerta_entre_jugador(jugador, contexto)
            and abs(jugador.x - self.x) < 32
        ):
            self._iniciar_minijuego(contexto)

    def _puerta_entre_jugador(self, jugador, contexto):
        return contexto["escenario"].hay_bloqueo_entre(
            self.piso,
            jugador.x,
            self.x,
            contexto["puerta_abierta"],
        )

    def _puede_detectar(self, jugador, contexto):
        return (
            contexto["estado_partida"] == "JUGANDO"
            and not contexto["apagon_activo"]
            and not jugador.en_escalera
            and not jugador.retenido
            and not contexto.get("minijuego_activo", False)
            and contexto.get("cd_inmunidad_global", 0) == 0
            and jugador.piso == self.piso
            and not self._puerta_entre_jugador(jugador, contexto)
        )

    def _limites_piso(self, contexto):
        min_x, max_x = self.min_x, self.max_x
        escenario = contexto["escenario"]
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
        return min_x, max_x

    def _patrullar(self, contexto):
        self.fase_paso += 0.16
        min_x, max_x = self._limites_piso(contexto)
        siguiente_x = self.x + self.vx
        if siguiente_x <= min_x:
            self.x = min_x
            self.vx = 1.4
        elif siguiente_x >= max_x:
            self.x = max_x
            self.vx = -1.4
        else:
            self.x = siguiente_x
        self.direccion = 1 if self.vx >= 0 else -1

    def _mover_hacia_x(self, x_objetivo, velocidad, contexto):
        min_x, max_x = self._limites_piso(contexto)
        x_objetivo = max(min_x, min(max_x, x_objetivo))
        dx = x_objetivo - self.x
        if dx != 0:
            self.direccion = 1 if dx > 0 else -1
        self.fase_paso += 0.26
        if abs(dx) <= velocidad:
            self.x = x_objetivo
            return True
        self.x += velocidad if dx > 0 else -velocidad
        return False

    def _escaleras_que_acercan(self, piso_objetivo, contexto):
        escenario = contexto["escenario"]
        escalera = escenario.obtener_siguiente_escalera(
            self.piso,
            piso_objetivo,
            self.x,
        )
        if escalera is None or escenario.hay_bloqueo_entre(
            self.piso,
            self.x,
            escalera["x"],
            contexto["puerta_abierta"],
        ):
            return []
        return [(escalera["x"], escalera["piso_destino"])]

    def _perseguir(self, jugador, contexto):
        if jugador.piso == self.piso:
            self._mover_hacia_x(jugador.x, 2.45, contexto)
            return

        escaleras = self._escaleras_que_acercan(jugador.piso, contexto)
        if not escaleras:
            return
        x_escalera, destino = min(escaleras, key=lambda e: abs(e[0] - self.x))
        if self._mover_hacia_x(x_escalera, 2.45, contexto):
            self.en_escalera = True
            self.destino_piso = destino
            self.destino_y = self.escenario.obtener_y_piso(destino)

    def _mover_escalera(self):
        self.fase_paso += 0.22
        dy = self.destino_y - self.y
        if abs(dy) <= 2.0:
            self.y = self.destino_y
            self.piso = self.destino_piso
            self.en_escalera = False
        else:
            self.y += 2.0 if dy > 0 else -2.0

    def _iniciar_minijuego(self, contexto):
        self.en_minijuego = True
        self.fase_actual = 1
        self._configurar_fase()
        sonidos = contexto.get("sonidos")
        if sonidos is not None:
            sonidos.reproducir("pokeball_lanzar")
        partida = contexto["partida"]
        partida.minijuego_activo = True
        partida.profesor_minijuego = self

    def _configurar_fase(self):
        self.ancho_zona, self.velocidad_cursor = CONFIGURACION_FASES[self.fase_actual]
        self.cursor = 0.0
        self.direccion_cursor = 1

    def _mover_cursor(self):
        self.cursor += self.direccion_cursor * self.velocidad_cursor
        if self.cursor >= 1.0:
            self.cursor = 1.0
            self.direccion_cursor = -1
        elif self.cursor <= 0.0:
            self.cursor = 0.0
            self.direccion_cursor = 1

    def manejar_evento(self, evento, contexto=None):
        if (
            not self.en_minijuego
            or evento.type != pygame.KEYDOWN
            or evento.key != pygame.K_SPACE
        ):
            return

        inicio_zona = (1 - self.ancho_zona) / 2
        fin_zona = (1 + self.ancho_zona) / 2
        if inicio_zona <= self.cursor <= fin_zona:
            if contexto is not None:
                sonidos = contexto.get("sonidos")
                if sonidos is not None:
                    sonidos.reproducir("tecla_ok")
            if self.fase_actual == 3:
                self._finalizar_minijuego(contexto, escapado=True)
            else:
                self.fase_actual += 1
                self._configurar_fase()
        else:
            self._finalizar_minijuego(contexto, escapado=False)

    def _finalizar_minijuego(self, contexto, escapado):
        if contexto is None:
            raise RuntimeError("Falta el contexto para finalizar la Pokéball")

        partida = contexto["partida"]
        jugador = contexto["jugador"]
        partida.minijuego_activo = False
        partida.profesor_minijuego = None
        partida.cd_inmunidad_global = 2 * FPS
        self.en_minijuego = False
        self.estado = "PATRULLA"
        self.timer_persecucion = 0
        self.cd_aturdido = 5 * FPS

        if escapado:
            mensaje = "¡Escapaste de la Pokéball!"
        else:
            jugador.faltas += 1
            sonidos = contexto.get("sonidos")
            if sonidos is not None:
                sonidos.reproducir("alerta_falta")
            mensaje = "¡Te atrapó la Pokéball! (+1 Falta)"
            if jugador.faltas >= MAX_FALTAS:
                partida.estado = "DERROTA"
        contexto["mostrar_mensaje"](mensaje, 120)

    def dibujar(self, surf, contexto):
        dibujar_personaje(
            surf,
            int(self.x),
            int(self.y),
            escala=1.08 * 1.1,
            direccion=self.direccion,
            fase_paso=0.0 if (contexto["apagon_activo"] or self.en_minijuego) else self.fase_paso,
            piel=(236, 196, 160),
            color_pelo=(30, 32, 38),
            estilo_pelo="corto",
            color_camisa=COLOR_POKEMON,
            color_camisa_sec=COLOR_BLANCO,
            tipo_torso="chaqueta",
            color_pantalon=(44, 72, 138),
            gorra=(COLOR_POKEMON, COLOR_BLANCO),
            expresion="alerta" if self.estado == "PERSECUCION" else "normal",
            accesorio_mano="pokeball",
            factor_ancho=1.58,
        )

        if contexto["apagon_activo"]:
            confusion = ui.f_peq.render("?!", True, (255, 220, 80))
            surf.blit(confusion, (self.x - confusion.get_width() // 2, self.y - 88))
        elif self.estado == "PERSECUCION":
            alerta = ui.f_peq.render("!", True, (255, 45, 45))
            surf.blit(alerta, (self.x - alerta.get_width() // 2, self.y - 88))

    def dibujar_minijuego(self, surf):
        ui.dibujar_velo_modal(surf)
        ancho_panel, alto_panel = 760, 250
        panel = pygame.Rect(
            (ANCHO - ancho_panel) // 2,
            (ALTO - alto_panel) // 2,
            ancho_panel,
            alto_panel,
        )
        pygame.draw.rect(surf, COLOR_TINTA, panel.move(5, 5), border_radius=18)
        pygame.draw.rect(surf, (198, 40, 40), panel, border_radius=18)
        pygame.draw.rect(surf, COLOR_TINTA, panel, 3, border_radius=18)
        pygame.draw.rect(
            surf, COLOR_TINTA, panel.inflate(-10, -10), 2, border_radius=14
        )

        titulo = ui.f_ui.render("¡TE LANZÓ UNA POKÉBALL!", True, COLOR_BLANCO)
        surf.blit(titulo, titulo.get_rect(center=(panel.centerx, panel.y + 30)))

        pantalla = pygame.Rect(
            panel.x + 22, panel.y + 58, panel.width - 44, 168
        )
        pygame.draw.rect(surf, (238, 242, 230), pantalla, border_radius=8)
        pygame.draw.rect(surf, COLOR_TINTA, pantalla, 3, border_radius=8)
        subtitulo = ui.f_ui.render(
            f"Pulsa [ESPACIO] en la zona verde — Movimiento {self.fase_actual}/3",
            True,
            COLOR_TINTA,
        )
        surf.blit(
            subtitulo,
            subtitulo.get_rect(center=(panel.centerx, pantalla.y + 30)),
        )

        barra = pygame.Rect(ANCHO // 2 - 230, pantalla.y + 82, 460, 34)
        pygame.draw.rect(surf, (218, 220, 210), barra)
        ancho_objetivo = int(barra.width * self.ancho_zona)
        zona = pygame.Rect(
            barra.centerx - ancho_objetivo // 2,
            barra.y,
            ancho_objetivo,
            barra.height,
        )
        pygame.draw.rect(surf, (65, 220, 105), zona)
        pygame.draw.line(
            surf, COLOR_TINTA, (zona.left, barra.y), (zona.left, barra.bottom), 2
        )
        pygame.draw.line(
            surf, COLOR_TINTA, (zona.right, barra.y), (zona.right, barra.bottom), 2
        )
        pygame.draw.rect(surf, COLOR_TINTA, barra, 3)

        x_cursor = barra.x + int(barra.width * self.cursor)
        pygame.draw.line(
            surf,
            COLOR_TINTA,
            (x_cursor, barra.y - 9),
            (x_cursor, barra.bottom + 9),
            7,
        )
        pygame.draw.line(
            surf,
            COLOR_CURSOR,
            (x_cursor, barra.y - 9),
            (x_cursor, barra.bottom + 9),
            3,
        )
        puntas_cursor = (
            (
                (
                    (x_cursor, barra.y - 17),
                    (x_cursor - 8, barra.y - 7),
                    (x_cursor + 8, barra.y - 7),
                ),
                (
                    (x_cursor, barra.y - 14),
                    (x_cursor - 5, barra.y - 8),
                    (x_cursor + 5, barra.y - 8),
                ),
            ),
            (
                (
                    (x_cursor, barra.bottom + 17),
                    (x_cursor - 8, barra.bottom + 7),
                    (x_cursor + 8, barra.bottom + 7),
                ),
                (
                    (x_cursor, barra.bottom + 14),
                    (x_cursor - 5, barra.bottom + 8),
                    (x_cursor + 5, barra.bottom + 8),
                ),
            ),
        )
        for punta, relleno in puntas_cursor:
            pygame.draw.polygon(surf, COLOR_TINTA, punta)
            pygame.draw.polygon(surf, COLOR_CURSOR, relleno)
