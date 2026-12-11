import math
import pygame

import ui
from config import (
    ANCHO, COLOR_AMBAR, COLOR_JUGADOR, COLOR_PROFE_ACT, COLOR_TINTA,
    COLOR_VERDE,
)
from entidades.personajes_gfx import dibujar_personaje
from escenarios import ESCENARIO_PABELLON_CENTRAL


class Jugador:
    def __init__(self, escenario=None):
        self.escenario = escenario or ESCENARIO_PABELLON_CENTRAL
        self.piso, self.x = self.escenario.inicio_jugador
        self.y = self.escenario.obtener_y_piso(self.piso)
        self.vel = 3.0
        self.factor_velocidad = 1.0
        self.timer_mod_velocidad = 0
        self.vel_escalera = 2.8
        self.dinero = 0
        self.faltas = 0
        self.cd_escalera = 0
        self.en_escalera = False
        self.destino_piso = self.piso
        self.destino_y = self.y
        self.timer_hablando = 0
        self.timer_abriendo = 0
        self.timer_actividad = 0
        self.retenido = False
        self.direccion = 1
        self.fase_paso = 0.0
        self.cd_sonido_escalera = 0

    def actualizar_modificador_velocidad(self):
        if self.timer_mod_velocidad > 0:
            self.timer_mod_velocidad -= 1
            if self.timer_mod_velocidad == 0:
                self.factor_velocidad = 1.0

    def mover(self, teclas, puerta_abierta, contexto=None):
        if self.cd_sonido_escalera > 0:
            self.cd_sonido_escalera -= 1
        if self.retenido:
            return
        if self.timer_actividad > 0:
            self.timer_actividad -= 1
            return
        if self.timer_hablando > 0:
            self.timer_hablando -= 1
            return
        if self.timer_abriendo > 0:
            self.timer_abriendo -= 1
            return
        if self.en_escalera:
            if (
                self.cd_sonido_escalera == 0
                and (
                    teclas[pygame.K_w]
                    or teclas[pygame.K_UP]
                    or teclas[pygame.K_s]
                    or teclas[pygame.K_DOWN]
                )
            ):
                sonidos = contexto.get("sonidos") if contexto else None
                if sonidos is not None:
                    sonidos.reproducir("paso_escalera")
                self.cd_sonido_escalera = 15
            self.fase_paso += 0.24
            dy = self.destino_y - self.y
            if abs(dy) <= self.vel_escalera:
                self.y = self.destino_y
                self.piso = self.destino_piso
                self.en_escalera = False
                self.cd_escalera = 10
            else:
                self.y += self.vel_escalera if dy > 0 else -self.vel_escalera
            return

        nx = self.x
        velocidad = self.vel * self.factor_velocidad
        moviendose = False
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            nx -= velocidad
            self.direccion = -1
            moviendose = True
        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            nx += velocidad
            self.direccion = 1
            moviendose = True
        self.fase_paso = (self.fase_paso + 0.25) if moviendose else 0.0
        min_x, max_x = self.escenario.limites_piso[self.piso]
        nx = max(min_x, min(max_x, nx))

        puerta = self.escenario.puerta_bloqueada
        if puerta is not None and puerta["piso"] == self.piso and not puerta_abierta:
            x_puerta = puerta["x"]
            margen = puerta.get("margen_jugador", 20)
            if self.x < x_puerta and nx > x_puerta - margen:
                nx = x_puerta - margen
            elif self.x > x_puerta and nx < x_puerta + margen:
                nx = x_puerta + margen
        self.x = nx

        if self.cd_escalera > 0:
            self.cd_escalera -= 1
            return
        for escalera in self.escenario.obtener_escaleras_en_piso(self.piso):
            if abs(self.x - escalera["x"]) < 30:
                if (
                    (teclas[pygame.K_w] or teclas[pygame.K_UP])
                    and self.piso == escalera["piso_inferior"]
                ):
                    self.en_escalera = True
                    self.x = escalera["x"]
                    self.destino_piso = escalera["piso_superior"]
                    self.destino_y = self.escenario.obtener_y_piso(self.destino_piso)
                    break
                elif (
                    (teclas[pygame.K_s] or teclas[pygame.K_DOWN])
                    and self.piso == escalera["piso_superior"]
                ):
                    self.en_escalera = True
                    self.x = escalera["x"]
                    self.destino_piso = escalera["piso_inferior"]
                    self.destino_y = self.escenario.obtener_y_piso(self.destino_piso)
                    break

    def dibujar(self, surf):
        expresion = "hablando" if self.timer_hablando > 0 else "normal"
        dibujar_personaje(
            surf,
            self.x,
            self.y,
            escala=1.02,
            direccion=self.direccion,
            fase_paso=self.fase_paso,
            piel=(238, 196, 158),
            color_pelo=(42, 30, 26),
            estilo_pelo="despeinado",
            color_camisa=COLOR_JUGADOR,
            color_camisa_sec=(220, 236, 252),
            tipo_torso="polera",
            color_pantalon=(38, 52, 78),
            color_zapatos=(44, 38, 36),
            mochila=(165, 110, 58),
            expresion=expresion,
            accesorio_mano="folleto" if self.timer_hablando > 0 else None,
        )
        # Flecha flotante sobre el jugador para identificarlo claramente
        osc = math.sin(pygame.time.get_ticks() * 0.008) * 2.5
        fx = int(self.x)
        fy_punta = int(self.y - 69 + osc)
        flecha = [
            (fx, fy_punta),
            (fx - 7, fy_punta - 9),
            (fx - 3, fy_punta - 9),
            (fx - 3, fy_punta - 15),
            (fx + 3, fy_punta - 15),
            (fx + 3, fy_punta - 9),
            (fx + 7, fy_punta - 9),
        ]
        pygame.draw.polygon(surf, (45, 140, 235), flecha)
        pygame.draw.polygon(surf, COLOR_TINTA, flecha, 2)

        if self.timer_hablando > 0:
            t_msg = ui.f_peq.render(
                self.escenario.frase_jugador, True, COLOR_JUGADOR
            )
            ancho_caja = t_msg.get_width() + 14
            cx = max(25 + ancho_caja // 2, min(ANCHO - 25 - ancho_caja // 2, int(self.x)))
            cy = int(self.y) - 110
            pygame.draw.rect(surf, (255, 255, 255), (cx - ancho_caja // 2, cy, ancho_caja, 24), border_radius=5)
            pygame.draw.rect(surf, COLOR_JUGADOR, (cx - ancho_caja // 2, cy, ancho_caja, 24), 2, border_radius=5)
            surf.blit(t_msg, (cx - t_msg.get_width() // 2, cy + 4))
        elif self.timer_abriendo > 0:
            timer_total = self.escenario.puerta_bloqueada.get("timer_abrir", 90)
            progreso = (timer_total - self.timer_abriendo) / timer_total
            bx, by = int(self.x) - 25, int(self.y) - 96
            pygame.draw.rect(surf, (255, 255, 255), (bx, by, 50, 10))
            pygame.draw.rect(surf, COLOR_AMBAR, (bx, by, int(50 * progreso), 10))
            pygame.draw.rect(surf, COLOR_TINTA, (bx, by, 50, 10), 1)
        elif self.timer_actividad > 0:
            t_ret = ui.f_peq.render("Retenido...", True, COLOR_PROFE_ACT)
            surf.blit(t_ret, (int(self.x) - t_ret.get_width() // 2, int(self.y) - 96))

        if self.timer_mod_velocidad > 0:
            indicador = "VEL +" if self.factor_velocidad > 1 else "SLOW"
            color = COLOR_VERDE if self.factor_velocidad > 1 else COLOR_AMBAR
            t_vel = ui.f_peq.render(indicador, True, color)
            surf.blit(t_vel, (int(self.x) - t_vel.get_width() // 2, int(self.y) - 96))
