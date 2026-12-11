import pygame
import random

import ui
from config import (
    COLOR_ESTUDIANTE, COLOR_RUMOR, COLOR_SILENCIADO, COLOR_TINTA,
)
from entidades.personajes_gfx import dibujar_personaje
from escenarios import ESCENARIO_PABELLON_CENTRAL


PIELES = (
    (246, 212, 180),
    (234, 190, 152),
    (212, 162, 122),
    (176, 124, 88),
)
COLORES_PELO = (
    (36, 28, 26),
    (74, 48, 32),
    (124, 78, 44),
    (178, 134, 68),
)
ESTILOS_PELO = ("corto", "despeinado", "flequillo", "coleta", "rizado")
ROPA_ESTUDIANTES = (
    (72, 118, 158),
    (82, 142, 108),
    (154, 78, 92),
    (112, 122, 138),
    (175, 132, 68),
    (96, 92, 146),
)
MOCHILAS = (
    (58, 72, 96),
    (148, 64, 58),
    (68, 112, 82),
    (110, 88, 66),
    None,
)


class Estudiante:
    def __init__(self, piso, lado=None, escenario=None):
        self.escenario = escenario or ESCENARIO_PABELLON_CENTRAL
        self.piso = piso
        min_inicio, max_inicio = self.escenario.inicio_estudiantes[piso]
        puerta = self.escenario.puerta_bloqueada
        if lado is not None and puerta is not None and puerta["piso"] == piso:
            margen_inicio = self.escenario.margen_inicio_estudiante
            if lado == "IZQ":
                self.x = random.randint(min_inicio, puerta["x"] - margen_inicio)
            else:
                self.x = random.randint(puerta["x"] + margen_inicio, max_inicio)
        else:
            self.x = random.randint(min_inicio, max_inicio)
        self.y = self.escenario.obtener_y_piso(self.piso)
        self.vx = random.choice([-0.9, 0.9])
        self.direccion = 1 if self.vx > 0 else -1
        self.entrada_lateral = None
        self.cooldown_puerta = 0
        self.vel_tienda = 1.8
        self.vel_escalera = 2.2
        self.tiene_rumor = False
        self.yendo_a_tienda = False
        self.en_tienda = False
        self.ya_cobrado = False
        self.silenciado = False
        self.timer_hablando = 0
        self.en_escalera = False
        self.destino_piso = piso
        self.destino_y = self.y
        impresora = self.escenario.impresora
        self.destino_impresora = impresora
        rango_x = impresora.get(
            "rango_x",
            (
                impresora.get("x_min", impresora["x"]),
                impresora.get("x_max", impresora["x"]),
            ),
        )
        self.tienda_x = random.randint(*rango_x)
        self.fase_paso = random.uniform(0.0, 6.28)
        self.apariencia = {
            "piel": random.choice(PIELES),
            "color_pelo": random.choice(COLORES_PELO),
            "estilo_pelo": random.choice(ESTILOS_PELO),
            "color_camisa": random.choice(ROPA_ESTUDIANTES),
            "tipo_torso": random.choice(("polera", "camisa")),
            "color_pantalon": random.choice(((45, 56, 78), (58, 54, 52), (72, 82, 94))),
            "mochila": random.choice(MOCHILAS),
            "lentes": random.choice((None, None, None, "rect", "redondos")),
            "gorra": random.choice((None, None, None, ((58, 92, 145), (40, 65, 105)))),
        }

    def actualizar(self, puerta_abierta, jugador=None, contexto=None):
        if self.cooldown_puerta > 0:
            self.cooldown_puerta -= 1
        if self.en_tienda:
            return
        if self.timer_hablando > 0:
            self.timer_hablando -= 1
            if self.timer_hablando == 0 and not self.silenciado:
                self.tiene_rumor = True
                sonidos = contexto.get("sonidos") if contexto else None
                if sonidos is not None:
                    sonidos.reproducir("rumor_convencido")
            return
        if (
            self.escenario.puertas_aula
            and not self.tiene_rumor
            and jugador is not None
            and jugador.piso == self.piso
            and not self.en_escalera
            and self.cooldown_puerta == 0
            and self.entrada_lateral is None
        ):
            for puerta_aula in self.escenario.puertas_aula:
                if (
                    puerta_aula["piso"] == self.piso
                    and abs(self.x - puerta_aula["x"]) < 35
                    and abs(jugador.x - self.x) < 115
                ):
                    nuevo_piso, x_inicio, direccion_entrada = (
                        self.escenario.obtener_entrada_lateral(self.piso)
                    )
                    self.piso = nuevo_piso
                    self.x = x_inicio
                    self.y = self.escenario.obtener_y_piso(nuevo_piso)
                    self.direccion = direccion_entrada
                    self.vx = abs(self.vx) * direccion_entrada
                    self.entrada_lateral = (
                        "IZQ" if direccion_entrada > 0 else "DER"
                    )
                    self.silenciado = False
                    self.cooldown_puerta = 180
                    sonidos = contexto.get("sonidos") if contexto else None
                    if sonidos is not None:
                        sonidos.reproducir("puerta_aula")
                    return
        if self.yendo_a_tienda and not self.silenciado:
            self.fase_paso += 0.25
            if self.en_escalera:
                dy = self.destino_y - self.y
                if abs(dy) <= self.vel_escalera:
                    self.y = self.destino_y
                    self.piso = self.destino_piso
                    self.en_escalera = False
                else:
                    self.y += self.vel_escalera if dy > 0 else -self.vel_escalera
                return
            piso_impresora = self.destino_impresora["piso"]
            if self.piso != piso_impresora:
                escalera_objetivo = self.escenario.obtener_siguiente_escalera(
                    self.piso,
                    piso_impresora,
                    self.x,
                )
                if escalera_objetivo is None:
                    return
                dx = escalera_objetivo["x"] - self.x
                if dx != 0:
                    self.direccion = 1 if dx > 0 else -1
                if abs(dx) <= self.vel_tienda:
                    self.x = escalera_objetivo["x"]
                    self.en_escalera = True
                    self.destino_piso = escalera_objetivo["piso_destino"]
                    self.destino_y = self.escenario.obtener_y_piso(self.destino_piso)
                else:
                    self.x += self.vel_tienda if dx > 0 else -self.vel_tienda
            else:
                dx = self.tienda_x - self.x
                if dx != 0:
                    self.direccion = 1 if dx > 0 else -1
                if abs(dx) <= self.vel_tienda:
                    self.x = self.tienda_x
                    self.en_tienda = True
                else:
                    self.x += self.vel_tienda if dx > 0 else -self.vel_tienda
            return

        self.fase_paso += 0.14
        self.x += self.vx
        min_x, max_x = self.escenario.limites_movimiento_estudiantes[self.piso]
        min_x_normal, max_x_normal = min_x, max_x
        puerta = self.escenario.puerta_bloqueada
        if puerta is not None and puerta["piso"] == self.piso and not puerta_abierta:
            x_puerta = puerta["x"]
            margen = puerta.get("margen_entidad", 24)
            if self.x < x_puerta:
                max_x = min(max_x, x_puerta - margen)
            else:
                min_x = max(min_x, x_puerta + margen)
        if self.entrada_lateral == "IZQ":
            limite_entrada = self.escenario.limites_piso[self.piso][0] - 10
            min_x = min(min_x, limite_entrada)
            self.vx = abs(self.vx)
            self.direccion = 1
        elif self.entrada_lateral == "DER":
            limite_entrada = self.escenario.limites_piso[self.piso][1] + 10
            max_x = max(max_x, limite_entrada)
            self.vx = -abs(self.vx)
            self.direccion = -1
        if self.x <= min_x:
            self.x = min_x
            self.vx = abs(self.vx)
            self.direccion = 1
        elif self.x >= max_x:
            self.x = max_x
            self.vx = -abs(self.vx)
            self.direccion = -1
        if (
            self.entrada_lateral == "IZQ"
            and self.x >= min_x_normal
        ) or (
            self.entrada_lateral == "DER"
            and self.x <= max_x_normal
        ):
            self.entrada_lateral = None
        if self.entrada_lateral is None and random.random() < 0.008:
            self.vx *= -1
            self.direccion = 1 if self.vx > 0 else -1

    def dibujar(self, surf):
        ap = self.apariencia
        if self.silenciado:
            color_camisa = COLOR_SILENCIADO
            color_pantalon = (55, 55, 62)
            expresion = "triste"
        elif self.tiene_rumor:
            color_camisa = COLOR_RUMOR
            color_pantalon = ap["color_pantalon"]
            expresion = "feliz"
        elif self.timer_hablando > 0:
            color_camisa = ap["color_camisa"]
            color_pantalon = ap["color_pantalon"]
            expresion = "hablando"
        else:
            color_camisa = ap["color_camisa"]
            color_pantalon = ap["color_pantalon"]
            expresion = "normal"

        dibujar_personaje(
            surf,
            self.x,
            self.y,
            escala=0.90,
            direccion=self.direccion,
            fase_paso=0.0 if (self.en_tienda or self.timer_hablando > 0) else self.fase_paso,
            piel=ap["piel"],
            color_pelo=ap["color_pelo"],
            estilo_pelo=ap["estilo_pelo"],
            color_camisa=color_camisa,
            tipo_torso=ap["tipo_torso"],
            color_pantalon=color_pantalon,
            mochila=ap["mochila"],
            lentes=ap["lentes"],
            gorra=ap["gorra"],
            expresion=expresion,
            accesorio_mano="folleto" if (self.tiene_rumor and not self.silenciado) else None,
            brillo_rumor=self.tiene_rumor and not self.silenciado,
        )

        if self.silenciado:
            t_x = ui.f_peq.render("X", True, (255, 95, 95))
            surf.blit(t_x, (self.x - t_x.get_width() // 2, self.y - 68))
        elif self.timer_hablando > 0:
            t_esc = ui.f_peq.render("...", True, COLOR_TINTA)
            surf.blit(t_esc, (self.x - t_esc.get_width() // 2, self.y - 72))
