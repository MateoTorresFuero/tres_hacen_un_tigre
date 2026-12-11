import pygame
import random

import ui
from config import (
    ANCHO, COLOR_AMBAR, COLOR_PROFE, COLOR_TINTA, COLOR_VISION_CERCA,
    COLOR_VISION_LEJOS, DISTANCIA_FALTA,
)
from entidades.personajes_gfx import dibujar_personaje
from entidades.profesores.base import ProfesorBase
from escenarios import ESCENARIO_PABELLON_CENTRAL


class ProfesorPatrulla(ProfesorBase):
    def __init__(self, piso, min_x, max_x, escenario=None):
        self.escenario = escenario or ESCENARIO_PABELLON_CENTRAL
        super().__init__(piso, min_x, max_x)
        self.x = random.randint(min_x + 40, max_x - 40)
        self.y = self.escenario.obtener_y_piso(self.piso)
        self.vx = random.choice([-1.2, 1.2])
        self.cd_falta = 0
        self.en_alerta = False
        self.fase_paso = 0.0

    def actualizar(self, contexto):
        jugador = contexto["jugador"]
        apagon_activo = contexto["apagon_activo"]
        self.en_alerta = False

        if (
            not apagon_activo
            and contexto.get("cd_inmunidad_global", 0) == 0
            and contexto["accion_sospechosa"]
            and jugador.piso == self.piso
        ):
            escenario = contexto["escenario"]
            puerta = escenario.puerta_bloqueada
            if (
                puerta is not None
                and escenario.hay_bloqueo_entre(
                    self.piso, jugador.x, self.x, contexto["puerta_abierta"]
                )
            ):
                self._mover(apagon_activo, contexto)
                return

            dir_x = 1 if self.vx > 0 else -1
            estudiante = next((e for e in contexto["estudiantes"] if e.timer_hablando > 0), None)
            dist_jug = (jugador.x - self.x) * dir_x
            dist_est = (estudiante.x - self.x) * dir_x if estudiante else -1
            if dist_jug >= 0 or dist_est >= 0:
                dist_min = min(d for d in (dist_jug, dist_est) if d >= 0)
                if dist_min <= DISTANCIA_FALTA:
                    if self.cd_falta == 0:
                        contexto["registrar_falta"](
                            self,
                            estudiante,
                            f"¡FALTA! El Profe del Piso {self.piso + 1} te atrapó",
                        )
                else:
                    self.en_alerta = True
                    contexto["marcar_preaviso"]()
        self._mover(apagon_activo, contexto)

    def _mover(self, apagon_activo, contexto):
        if self.cd_falta > 0:
            self.cd_falta -= 1
        if apagon_activo:
            self.en_alerta = False
            return
        self.fase_paso += 0.18 if self.en_alerta else 0.14
        velocidad = self.vx * 1.35 if self.en_alerta else self.vx
        siguiente_x = self.x + velocidad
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
        if siguiente_x <= min_x:
            self.x = min_x
            self.vx = abs(self.vx)
        elif siguiente_x >= max_x:
            self.x = max_x
            self.vx = -abs(self.vx)
        else:
            self.x = siguiente_x

    def dibujar(self, surf, contexto):
        apagon_activo = contexto["apagon_activo"]
        if not apagon_activo:
            dir_x = 1 if self.vx > 0 else -1
            limite_izq = max(20, self.min_x - 25)
            limite_der = min(ANCHO - 20, self.max_x + 25)
            if dir_x > 0:
                x_cerca_ini = self.x
                x_cerca_fin = min(limite_der, self.x + DISTANCIA_FALTA)
                x_lejos_ini, x_lejos_fin = x_cerca_fin, limite_der
            else:
                x_cerca_fin = self.x
                x_cerca_ini = max(limite_izq, self.x - DISTANCIA_FALTA)
                x_lejos_fin, x_lejos_ini = x_cerca_ini, limite_izq
            ancho_lejos = int(x_lejos_fin - x_lejos_ini)
            if ancho_lejos > 0:
                s_lejos = pygame.Surface((ancho_lejos, 75), pygame.SRCALPHA)
                s_lejos.fill(COLOR_VISION_LEJOS)
                surf.blit(s_lejos, (x_lejos_ini, self.y - 72))
            ancho_cerca = int(x_cerca_fin - x_cerca_ini)
            if ancho_cerca > 0:
                s_cerca = pygame.Surface((ancho_cerca, 75), pygame.SRCALPHA)
                s_cerca.fill(COLOR_VISION_CERCA)
                surf.blit(s_cerca, (x_cerca_ini, self.y - 72))
        dibujar_personaje(
            surf,
            self.x,
            self.y,
            escala=1.08,
            direccion=1 if self.vx >= 0 else -1,
            fase_paso=0.0 if apagon_activo else self.fase_paso,
            piel=(236, 198, 166),
            color_pelo=(150, 152, 160),
            estilo_pelo="calvo_lados",
            color_camisa=COLOR_PROFE,
            color_camisa_sec=(245, 245, 248),
            tipo_torso="saco",
            color_pantalon=(42, 38, 56),
            lentes="rect",
            vello_facial="bigote",
            expresion="alerta" if self.en_alerta else "normal",
            accesorio_mano="carpeta",
        )
        t = ui.f_peq.render("PROFE", True, COLOR_PROFE)
        surf.blit(t, (self.x - t.get_width() // 2, self.y - 84))
        if apagon_activo:
            t_ap = ui.f_peq.render("?!", True, (255, 220, 80))
            surf.blit(t_ap, (self.x - t_ap.get_width() // 2, self.y - 102))
        elif self.en_alerta:
            pygame.draw.circle(surf, COLOR_AMBAR, (int(self.x), int(self.y) - 96), 11)
            t_al = ui.f_peq.render("!", True, (255, 255, 255))
            surf.blit(t_al, (self.x - t_al.get_width() // 2, self.y - 104))
