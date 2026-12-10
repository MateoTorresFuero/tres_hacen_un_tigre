import pygame
import sys

import ui
from config import (
    ANCHO, COLOR_AMBAR, COLOR_JUGADOR, COLOR_ROJO,
    COLOR_VERDE, FPS, MAX_FALTAS,
)
from entidades.jugador import Jugador
from niveles import NIVELES


class Partida:
    def __init__(self):
        self.nivel_actual = 1
        self._cargar_nivel(self.nivel_actual)
        self.estado = "MENU"

    def _cargar_nivel(self, numero):
        self.nivel_actual = numero
        self.config_nivel = NIVELES[numero]
        self.escenario = self.config_nivel["escenario"]
        self.jugador = Jugador(self.escenario)
        self.minijuego_activo = False
        self.profesor_minijuego = None
        self.cd_inmunidad_global = 0
        entidades = self.config_nivel["factory_entidades"](self.escenario)
        self.estudiantes = entidades["estudiantes"]
        self.profesores = entidades["profesores"]
        self.camaras = entidades["camaras"]
        self.tiempo = self.config_nivel["duracion"]
        self.apagon_timer = 0
        self.cd_luz = 0
        self.hoja_usada = False
        self.puerta_abierta = False
        self.mensaje = ""
        self.timer_mensaje = 0
        self.pillado_pos = None
        self.timer_pillado = 0
        self.preaviso_activo = False
        self.estado = "JUGANDO"

    def _contexto_profesores(self, apagon_activo):
        return {
            "jugador": self.jugador,
            "estudiantes": self.estudiantes,
            "camaras": self.camaras,
            "apagon_activo": apagon_activo,
            "puerta_abierta": self.puerta_abierta,
            "escenario": self.escenario,
            "estado_partida": self.estado,
            "partida": self,
            "minijuego_activo": self.minijuego_activo,
            "cd_inmunidad_global": self.cd_inmunidad_global,
            "accion_sospechosa": False,
            "registrar_falta": self._registrar_falta_profesor,
            "marcar_preaviso": self._marcar_preaviso,
            "mostrar_mensaje": self._mostrar_mensaje,
            "cd_luz": self.cd_luz,
            "hoja_usada": self.hoja_usada,
            "apagon_timer": self.apagon_timer,
        }

    def _mostrar_mensaje(self, mensaje, duracion):
        self.mensaje = mensaje
        self.timer_mensaje = duracion

    def _marcar_preaviso(self):
        self.preaviso_activo = True

    def _registrar_falta_profesor(self, profesor, estudiante, prefijo):
        jugador = self.jugador
        jugador.faltas += 1
        profesor.cd_falta = 90
        jugador.timer_hablando = 0
        jugador.timer_abriendo = 0
        if estudiante:
            estudiante.silenciado = True
            estudiante.timer_hablando = 0
        self.pillado_pos = (jugador.x, jugador.y - 75)
        self.timer_pillado = 70
        self._mostrar_mensaje(f"{prefijo} ({jugador.faltas}/{MAX_FALTAS})", 100)
        if jugador.faltas >= MAX_FALTAS:
            self.estado = "DERROTA"

    def _manejar_evento(self, evento):
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if evento.type != pygame.KEYDOWN:
            return

        if self.minijuego_activo and self.estado == "JUGANDO":
            if self.profesor_minijuego is None:
                raise RuntimeError("Hay un minijuego activo sin profesor responsable")
            contexto = self._contexto_profesores(self.apagon_timer > 0)
            self.profesor_minijuego.manejar_evento(evento, contexto)
            return

        if self.estado == "MENU" and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.estado = "JUGANDO"
        elif self.estado == "NIVEL_COMPLETADO" and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
            self._cargar_nivel(self.nivel_actual + 1)
        elif self.estado == "DERROTA" and evento.key == pygame.K_r:
            self._cargar_nivel(self.nivel_actual)
        elif self.estado == "VICTORIA" and evento.key == pygame.K_r:
            self._cargar_nivel(1)
            self.estado = "MENU"
        elif (
            self.estado == "JUGANDO"
            and not self.jugador.en_escalera
            and self.jugador.timer_hablando == 0
            and self.jugador.timer_abriendo == 0
            and self.jugador.timer_actividad == 0
            and not self.jugador.retenido
        ):
            if evento.key == pygame.K_SPACE:
                for estudiante in self.estudiantes:
                    if (
                        estudiante.piso == self.jugador.piso
                        and not estudiante.tiene_rumor
                        and not estudiante.silenciado
                        and estudiante.timer_hablando == 0
                        and abs(estudiante.x - self.jugador.x) < 55
                    ):
                        if self.escenario.hay_bloqueo_entre(
                            self.jugador.piso,
                            self.jugador.x,
                            estudiante.x,
                            self.puerta_abierta,
                        ):
                            continue
                        self.jugador.timer_hablando = 120
                        estudiante.timer_hablando = 120
                        break
            if evento.key == pygame.K_e:
                puerta = self.escenario.puerta_bloqueada
                caja_luz = self.escenario.caja_luz
                hoja_curso = self.escenario.hoja_curso
                if (
                    puerta is not None
                    and self.jugador.piso == puerta["piso"]
                    and not self.puerta_abierta
                    and abs(self.jugador.x - puerta["x"]) < 55
                ):
                    self.jugador.timer_abriendo = puerta.get("timer_abrir", 90)
                elif (
                    caja_luz is not None
                    and self.jugador.piso == caja_luz["piso"]
                    and abs(self.jugador.x - caja_luz["x"]) < 55
                    and self.cd_luz == 0
                ):
                    self.apagon_timer = 6 * FPS
                    self.cd_luz = 15 * FPS
                    self._mostrar_mensaje("¡APAGÓN! Profesores y cámara cegados 6s", 90)
                elif (
                    hoja_curso is not None
                    and self.jugador.piso == hoja_curso["piso"]
                    and abs(self.jugador.x - hoja_curso["x"]) < 55
                    and not self.hoja_usada
                ):
                    self.hoja_usada = True
                    disponibles = [
                        e for e in self.estudiantes
                        if not e.tiene_rumor and not e.silenciado and e.timer_hablando == 0
                    ]
                    convencidos = 0
                    for estudiante in disponibles[:3]:
                        estudiante.tiene_rumor = True
                        convencidos += 1
                    self._mostrar_mensaje(f"¡Hoja alterada! {convencidos} alumnos creen el rumor", 100)

        contexto = self._contexto_profesores(self.apagon_timer > 0)
        for profesor in self.profesores:
            profesor.manejar_evento(evento, contexto)

    def _dibujar_estado(self):
        if self.estado == "MENU":
            ui.pantalla_mensaje(
                "¿ERA IMPRESO?! — 3 PISOS",
                "Tres personas hacen un tigre",
                COLOR_JUGADOR,
                [
                    "Muévete con [A / D], usa escaleras con [W / S] y da el rumor con [ESPACIO].",
                    "Cuando 3 alumnos crean el rumor, bajarán juntos a tu tienda (+10 Pts).",
                    "",
                    "¡CUIDADO! Hacer ruido frente a un Profesor o la Cámara da FALTAS (3 = pierdes).",
                    "En el Nivel 3, el PROFE ACT. te desafía a escribir una palabra.",
                    "",
                    "OBJETOS [E]: Puerta (Piso 2) | Caja Eléctrica (Piso 1) | Hoja (Piso 3).",
                    f"Meta: Junta {self.config_nivel['meta_dinero']} Pts antes de que acaben los {self.config_nivel['duracion']}s.",
                    "",
                    "Presiona [ENTER] o [ESPACIO] para comenzar",
                ],
            )
        elif self.estado == "NIVEL_COMPLETADO":
            siguiente = NIVELES[self.nivel_actual + 1]
            ui.pantalla_mensaje(
                f"¡NIVEL {self.nivel_actual} SUPERADO!",
                f"Puntos: {self.jugador.dinero} Pts.",
                COLOR_VERDE,
                [
                    f"El siguiente es {siguiente['nombre']}.",
                    "",
                    "Presiona [ENTER] o [ESPACIO] para continuar",
                ],
            )
        elif self.estado == "VICTORIA":
            ui.pantalla_mensaje(
                "VICTORIA",
                "¡Completaste los 4 niveles!",
                COLOR_VERDE,
                [
                    f"Nivel superado: {self.config_nivel['nombre']}.",
                    f"Puntos: {self.jugador.dinero} Pts con {self.jugador.faltas}/{MAX_FALTAS} faltas.",
                    "",
                    "Presiona [R] para volver al Nivel 1",
                ],
            )
        elif self.estado == "DERROTA":
            ui.pantalla_mensaje(
                "¡TIENDA CLAUSURADA!",
                "Acumulaste 3 faltas o se acabó el tiempo.",
                COLOR_ROJO,
                [f"Puntos: {self.jugador.dinero} Pts | Faltas: {self.jugador.faltas}/{MAX_FALTAS}", "", "Presiona [R] para reintentar"],
            )

    def _actualizar(self):
        jugador = self.jugador
        minijuego_al_iniciar = self.minijuego_activo
        self.tiempo -= 1 / FPS
        if self.tiempo <= 0:
            self.estado = "DERROTA"
            return False
        if self.apagon_timer > 0:
            self.apagon_timer -= 1
        if self.cd_luz > 0:
            self.cd_luz -= 1
        jugador.actualizar_modificador_velocidad()

        if minijuego_al_iniciar:
            for estudiante in self.estudiantes:
                estudiante.actualizar(self.puerta_abierta, jugador)
            if self.profesor_minijuego is None:
                raise RuntimeError("Hay un minijuego activo sin profesor responsable")
            contexto = self._contexto_profesores(self.apagon_timer > 0)
            self.profesor_minijuego.actualizar(contexto)
            if self.timer_mensaje > 0:
                self.timer_mensaje -= 1
            if self.timer_pillado > 0:
                self.timer_pillado -= 1
            return True

        era_abriendo = jugador.timer_abriendo > 0
        jugador.mover(pygame.key.get_pressed(), self.puerta_abierta)
        puerta = self.escenario.puerta_bloqueada
        if (
            era_abriendo
            and jugador.timer_abriendo == 0
            and puerta is not None
            and not self.puerta_abierta
            and jugador.faltas < MAX_FALTAS
        ):
            if (
                jugador.piso == puerta["piso"]
                and abs(jugador.x - puerta["x"]) < 55
            ):
                self.puerta_abierta = True
                self._mostrar_mensaje("¡Puerta abierta! Ya puedes cruzar al Piso 3", 80)

        for estudiante in self.estudiantes:
            estudiante.actualizar(self.puerta_abierta, jugador)

        apagon_activo = self.apagon_timer > 0
        contexto = self._contexto_profesores(apagon_activo)
        for profesor in self.profesores:
            if profesor.fase_actualizacion == "antes_camara":
                profesor.actualizar(contexto)
                if self.minijuego_activo:
                    if self.timer_mensaje > 0:
                        self.timer_mensaje -= 1
                    if self.timer_pillado > 0:
                        self.timer_pillado -= 1
                    return True

        for camara in self.camaras:
            camara.actualizar(apagon_activo)
        for camara in self.camaras:
            if (
                not apagon_activo
                and camara.activa
                and camara.cd_falta == 0
                and jugador.piso == camara.piso
                and jugador.timer_hablando > 0
                and camara.min_x <= jugador.x <= camara.max_x
            ):
                jugador.faltas += 1
                camara.cd_falta = 90
                jugador.timer_hablando = 0
                estudiante_hablando = next(
                    (e for e in self.estudiantes if e.timer_hablando > 0),
                    None,
                )
                if estudiante_hablando:
                    estudiante_hablando.silenciado = True
                    estudiante_hablando.timer_hablando = 0
                self.pillado_pos = (jugador.x, jugador.y - 75)
                self.timer_pillado = 70
                self._mostrar_mensaje(
                    f"¡CÁMARA! Te grabó diciendo el rumor ({jugador.faltas}/{MAX_FALTAS})",
                    100,
                )
                if jugador.faltas >= MAX_FALTAS:
                    self.estado = "DERROTA"
                break

        self.preaviso_activo = False
        contexto["accion_sospechosa"] = (
            jugador.timer_hablando > 0 or jugador.timer_abriendo > 0
        ) and not jugador.en_escalera
        for profesor in self.profesores:
            if profesor.fase_actualizacion == "despues_camara":
                profesor.actualizar(contexto)
                if self.minijuego_activo:
                    break

        if self.estado == "DERROTA":
            return True

        esperando_trio = [
            e for e in self.estudiantes
            if e.tiene_rumor and not e.yendo_a_tienda and not e.en_tienda and not e.silenciado
        ]
        if len(esperando_trio) >= 3:
            for estudiante in esperando_trio[:3]:
                estudiante.yendo_a_tienda = True
            self._mostrar_mensaje("¡Ya son 3! Los 3 bajan juntos a imprimir", 90)

        en_tienda_pendientes = [e for e in self.estudiantes if e.en_tienda and not e.ya_cobrado]
        if len(en_tienda_pendientes) >= 3:
            jugador.dinero += 10
            for estudiante in en_tienda_pendientes[:3]:
                estudiante.ya_cobrado = True
            self._mostrar_mensaje("¡Los 3 imprimieron juntos! +10 Pts", 90)
            if jugador.dinero >= self.config_nivel["meta_dinero"]:
                self.estado = (
                    "VICTORIA"
                    if self.nivel_actual == len(NIVELES)
                    else "NIVEL_COMPLETADO"
                )

        if self.timer_mensaje > 0:
            self.timer_mensaje -= 1
        if self.timer_pillado > 0:
            self.timer_pillado -= 1
        if self.cd_inmunidad_global > 0 and not minijuego_al_iniciar:
            self.cd_inmunidad_global -= 1
        return True

    def _dibujar(self):
        jugador = self.jugador
        apagon_activo = self.apagon_timer > 0
        contexto = self._contexto_profesores(apagon_activo)
        ui.dibujar_escenario(ui.pantalla, contexto)
        for profesor in self.profesores:
            profesor.dibujar(ui.pantalla, contexto)
        for estudiante in self.estudiantes:
            estudiante.dibujar(ui.pantalla)
        if self.timer_pillado > 0 and self.pillado_pos:
            t_pil = ui.f_ui.render("¡FALTA!", True, COLOR_ROJO)
            ui.pantalla.blit(t_pil, (self.pillado_pos[0] - t_pil.get_width() // 2, self.pillado_pos[1]))
        jugador.dibujar(ui.pantalla)
        esperando_count = sum(
            1 for e in self.estudiantes
            if e.tiene_rumor and not e.yendo_a_tienda and not e.en_tienda and not e.silenciado
        )
        ui.dibujar_hud(
            ui.pantalla, jugador, self.tiempo, esperando_count, self.apagon_timer,
            self.nivel_actual, len(NIVELES), self.config_nivel["meta_dinero"],
        )
        if self.preaviso_activo:
            t_pre = ui.f_sub.render("¡PREAVISO DE ALARMA! El Profe te vio a lo lejos", True, COLOR_AMBAR)
            pygame.draw.rect(ui.pantalla, (255, 248, 215), (ANCHO // 2 - t_pre.get_width() // 2 - 12, 65, t_pre.get_width() + 24, 34), border_radius=6)
            pygame.draw.rect(ui.pantalla, COLOR_AMBAR, (ANCHO // 2 - t_pre.get_width() // 2 - 12, 65, t_pre.get_width() + 24, 34), 2, border_radius=6)
            ui.pantalla.blit(t_pre, (ANCHO // 2 - t_pre.get_width() // 2, 70))
        elif self.timer_mensaje > 0:
            color_mensaje = COLOR_ROJO if ("FALTA" in self.mensaje or "CÁMARA" in self.mensaje) else COLOR_VERDE
            t_m = ui.f_sub.render(self.mensaje, True, color_mensaje)
            pygame.draw.rect(ui.pantalla, (255, 255, 240), (ANCHO // 2 - t_m.get_width() // 2 - 12, 65, t_m.get_width() + 24, 34), border_radius=6)
            pygame.draw.rect(ui.pantalla, color_mensaje, (ANCHO // 2 - t_m.get_width() // 2 - 12, 65, t_m.get_width() + 24, 34), 2, border_radius=6)
            ui.pantalla.blit(t_m, (ANCHO // 2 - t_m.get_width() // 2, 70))
        if self.minijuego_activo:
            if self.profesor_minijuego is None:
                raise RuntimeError("Hay un minijuego activo sin profesor responsable")
            self.profesor_minijuego.dibujar_minijuego(ui.pantalla)
        pygame.display.flip()

    def ejecutar(self):
        while True:
            ui.reloj.tick(FPS)
            for evento in pygame.event.get():
                self._manejar_evento(evento)
            if self.estado in ("MENU", "NIVEL_COMPLETADO", "VICTORIA", "DERROTA"):
                self._dibujar_estado()
                continue
            if not self._actualizar():
                continue
            self._dibujar()


def jugar():
    return Partida().ejecutar()
