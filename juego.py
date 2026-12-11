import pygame
import sys

import portada
import ui
from config import (
    ANCHO, COLOR_AMBAR, COLOR_ROJO,
    COLOR_VERDE, FPS, MAX_FALTAS,
)
from entidades.jugador import Jugador
from niveles import NIVELES
from sonidos import GestorSonidos


class Partida:
    def __init__(self):
        self.sonidos = GestorSonidos()
        self.nivel_actual = 1
        self.estrellas_por_nivel = {numero: 0 for numero in NIVELES}
        self.mejores_puntajes = {numero: 0 for numero in NIVELES}
        self.nivel_seleccionado_menu = 1
        self.mostrar_controles = False
        self.tick_menu = 0
        self._estado_audio = None
        self._cargar_nivel(self.nivel_actual)
        self.estado = "MENU"

    def _sincronizar_audio_estado(self):
        if self.estado == self._estado_audio:
            return
        self._estado_audio = self.estado
        if self.estado in ("VICTORIA", "NIVEL_COMPLETADO"):
            ui.precargar_gif("victoria.gif")
            ui.reproducir_audio_estado("victoria.mp3", loop=True)
        elif self.estado == "DERROTA":
            ui.precargar_gif("derrota.gif")
            ui.reproducir_audio_estado("derrota.wav", loop=True)
        elif self.estado == "MENU":
            ui.reproducir_audio_estado("musica_portada.wav", loop=True, volumen=0.28)
        elif self.estado == "JUGANDO":
            ui.reproducir_audio_estado("musica_juego.wav", loop=True, volumen=0.28)
        else:
            ui.detener_audio_estado()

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
            "sonidos": self.sonidos,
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
        self.sonidos.reproducir("alerta_falta")
        profesor.cd_falta = 90
        jugador.timer_hablando = 0
        jugador.timer_abriendo = 0
        if estudiante:
            estudiante.silenciado = True
            estudiante.timer_hablando = 0
        self.pillado_pos = (jugador.x, jugador.y - 96)
        self.timer_pillado = 70
        self._mostrar_mensaje(f"{prefijo} ({jugador.faltas}/{MAX_FALTAS})", 100)
        if jugador.faltas >= MAX_FALTAS:
            self.estado = "DERROTA"

    def _registrar_progreso_nivel(self):
        puntaje = self.jugador.dinero + max(0, int(self.tiempo))
        estrellas = 3
        if self.jugador.faltas == 0:
            estrellas += 1
        if self.tiempo >= self.config_nivel["duracion"] * 0.25:
            estrellas += 1
        estrellas = min(5, estrellas)

        if puntaje > self.mejores_puntajes[self.nivel_actual]:
            self.mejores_puntajes[self.nivel_actual] = puntaje
        if estrellas > self.estrellas_por_nivel[self.nivel_actual]:
            self.estrellas_por_nivel[self.nivel_actual] = estrellas

    def _manejar_evento_menu(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.mostrar_controles:
                self.mostrar_controles = False
                return
            if portada.rect_boton_controles().collidepoint(evento.pos):
                self.mostrar_controles = True
                return
            nivel = portada.obtener_nivel_en_posicion(evento.pos)
            if nivel is not None:
                self.nivel_seleccionado_menu = nivel
                self._cargar_nivel(nivel)
            return

        if evento.type != pygame.KEYDOWN:
            return

        if self.mostrar_controles:
            if evento.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.mostrar_controles = False
            return

        teclas_numero = {
            pygame.K_1: 1,
            pygame.K_2: 2,
            pygame.K_3: 3,
            pygame.K_4: 4,
            pygame.K_5: 5,
        }
        if evento.key in teclas_numero and teclas_numero[evento.key] in NIVELES:
            nivel = teclas_numero[evento.key]
            self.nivel_seleccionado_menu = nivel
            self._cargar_nivel(nivel)
        elif evento.key in (pygame.K_LEFT, pygame.K_a, pygame.K_DOWN, pygame.K_s):
            self.nivel_seleccionado_menu = (
                len(NIVELES)
                if self.nivel_seleccionado_menu == 1
                else self.nivel_seleccionado_menu - 1
            )
        elif evento.key in (pygame.K_RIGHT, pygame.K_d, pygame.K_UP, pygame.K_w):
            self.nivel_seleccionado_menu = (
                1
                if self.nivel_seleccionado_menu == len(NIVELES)
                else self.nivel_seleccionado_menu + 1
            )
        elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
            self._cargar_nivel(self.nivel_seleccionado_menu)
        elif evento.key in (pygame.K_c, pygame.K_h):
            self.mostrar_controles = True

    def _manejar_evento(self, evento):
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if self.estado == "MENU":
            self._manejar_evento_menu(evento)
            return
        if evento.type != pygame.KEYDOWN:
            return

        if self.minijuego_activo and self.estado == "JUGANDO":
            if self.profesor_minijuego is None:
                raise RuntimeError("Hay un minijuego activo sin profesor responsable")
            contexto = self._contexto_profesores(self.apagon_timer > 0)
            self.profesor_minijuego.manejar_evento(evento, contexto)
            return

        if self.estado == "JUGANDO" and evento.key == pygame.K_ESCAPE:
            self.estado = "MENU"
            return

        if self.estado == "NIVEL_COMPLETADO" and evento.key in (pygame.K_RETURN, pygame.K_SPACE):
            self._cargar_nivel(self.nivel_actual + 1)
        elif self.estado == "NIVEL_COMPLETADO" and evento.key in (pygame.K_m, pygame.K_ESCAPE):
            self.nivel_seleccionado_menu = min(len(NIVELES), self.nivel_actual + 1)
            self.estado = "MENU"
        elif self.estado == "DERROTA" and evento.key == pygame.K_r:
            self._cargar_nivel(self.nivel_actual)
        elif self.estado == "DERROTA" and evento.key in (pygame.K_m, pygame.K_ESCAPE):
            self.nivel_seleccionado_menu = self.nivel_actual
            self.estado = "MENU"
        elif self.estado == "VICTORIA" and evento.key == pygame.K_r:
            self._cargar_nivel(1)
            self.estado = "MENU"
        elif self.estado == "VICTORIA" and evento.key in (pygame.K_m, pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
            self.nivel_seleccionado_menu = 1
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
                        self.sonidos.reproducir("rumor_murmullo")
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
                    self.sonidos.reproducir("apagon_off")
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
            self.tick_menu += 1
            portada.dibujar_portada(
                ui.pantalla,
                NIVELES,
                sum(self.mejores_puntajes.values()),
                self.estrellas_por_nivel,
                self.mejores_puntajes,
                self.nivel_seleccionado_menu,
                pygame.mouse.get_pos(),
                self.mostrar_controles,
                self.tick_menu,
            )
            pygame.display.flip()
        elif self.estado == "NIVEL_COMPLETADO":
            siguiente = NIVELES[self.nivel_actual + 1]
            ui.pantalla_mensaje(
                f"¡NIVEL {self.nivel_actual} SUPERADO!",
                f"Puntos: {self.jugador.dinero} Pts.",
                COLOR_VERDE,
                [
                    f"El siguiente es {siguiente['nombre']}.",
                    "",
                    "Presiona [ENTER] o [ESPACIO] para continuar | [M] Mapa",
                ],
                gif_nombre="victoria.gif",
            )
        elif self.estado == "VICTORIA":
            ui.pantalla_mensaje(
                "VICTORIA",
                f"¡Completaste los {len(NIVELES)} niveles!",
                COLOR_VERDE,
                [
                    f"Nivel superado: {self.config_nivel['nombre']}.",
                    f"Puntos: {self.jugador.dinero} Pts con {self.jugador.faltas}/{MAX_FALTAS} faltas.",
                    "",
                    "Presiona [ENTER] o [M] para volver al mapa | [R] Reiniciar",
                ],
                gif_nombre="victoria.gif",
            )
        elif self.estado == "DERROTA":
            ui.pantalla_mensaje(
                "¡TIENDA CLAUSURADA!",
                "Acumulaste 3 faltas o se acabó el tiempo.",
                COLOR_ROJO,
                [
                    f"Puntos: {self.jugador.dinero} Pts | Faltas: {self.jugador.faltas}/{MAX_FALTAS}",
                    "",
                    "Presiona [R] para reintentar | [M] Volver al mapa",
                ],
                gif_nombre="derrota.gif",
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
            if self.apagon_timer == 0:
                self.sonidos.reproducir("apagon_on")
        if self.cd_luz > 0:
            self.cd_luz -= 1
        jugador.actualizar_modificador_velocidad()

        if minijuego_al_iniciar:
            contexto = self._contexto_profesores(self.apagon_timer > 0)
            for estudiante in self.estudiantes:
                estudiante.actualizar(self.puerta_abierta, jugador, contexto)
            if self.profesor_minijuego is None:
                raise RuntimeError("Hay un minijuego activo sin profesor responsable")
            self.profesor_minijuego.actualizar(contexto)
            if self.timer_mensaje > 0:
                self.timer_mensaje -= 1
            if self.timer_pillado > 0:
                self.timer_pillado -= 1
            return True

        era_abriendo = jugador.timer_abriendo > 0
        jugador.mover(
            pygame.key.get_pressed(),
            self.puerta_abierta,
            self._contexto_profesores(self.apagon_timer > 0),
        )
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
                self.sonidos.reproducir("puerta_abrir")
                self._mostrar_mensaje("¡Puerta abierta! Ya puedes cruzar al Piso 3", 80)

        apagon_activo = self.apagon_timer > 0
        contexto = self._contexto_profesores(apagon_activo)
        for estudiante in self.estudiantes:
            estudiante.actualizar(self.puerta_abierta, jugador, contexto)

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
                self.sonidos.reproducir("alerta_falta")
                camara.cd_falta = 90
                jugador.timer_hablando = 0
                estudiante_hablando = next(
                    (e for e in self.estudiantes if e.timer_hablando > 0),
                    None,
                )
                if estudiante_hablando:
                    estudiante_hablando.silenciado = True
                    estudiante_hablando.timer_hablando = 0
                self.pillado_pos = (jugador.x, jugador.y - 96)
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
                self._registrar_progreso_nivel()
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
        if self.nivel_actual == 1 and self.escenario.id == "tutorial":
            convencidos = sum(
                1
                for estudiante in self.estudiantes
                if estudiante.tiene_rumor and not estudiante.silenciado
            )
            if convencidos >= 3:
                mensaje_locutor = (
                    "¡Logrado! Mira cómo van en grupo hacia IMPRESIONES. "
                    "Espera a que lleguen al mostrador para sumar tus 10 Pts."
                )
            elif jugador.faltas >= 1:
                mensaje_locutor = (
                    "¡Cuidado con el cono rojo del Profe! Hablar frente a él suma "
                    "FALTAS (3 = derrota). Usa [E] en la Caja Eléctrica de la "
                    "derecha para hacer un apagón."
                )
            elif convencidos >= 1:
                mensaje_locutor = (
                    "¡Ya cayó uno! Recuerda: 'tres hacen un tigre'. Convence a 3 "
                    "estudiantes para que vayan juntos a IMPRESIONES (+10 Pts)."
                )
            else:
                mensaje_locutor = (
                    "¡Ey, cachimbo! Esparce el rumor antes de entregar el trabajo. "
                    "Muévete con [A / D] o Flechas y mantén [ESPACIO] junto a un "
                    "estudiante."
                )
            ui.dibujar_panel_locutor(ui.pantalla, mensaje_locutor)
        if self.preaviso_activo:
            ui.dibujar_banner_mensaje(
                ui.pantalla,
                "¡PREAVISO DE ALARMA! El Profe te vio a lo lejos",
                "preaviso",
            )
        elif self.timer_mensaje > 0:
            tipo_mensaje = "falta" if "FALTA" in self.mensaje else "positivo"
            ui.dibujar_banner_mensaje(ui.pantalla, self.mensaje, tipo_mensaje)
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
            self._sincronizar_audio_estado()
            if self.estado in ("MENU", "NIVEL_COMPLETADO", "VICTORIA", "DERROTA"):
                self._dibujar_estado()
                continue
            if not self._actualizar():
                self._sincronizar_audio_estado()
                continue
            self._sincronizar_audio_estado()
            self._dibujar()


def jugar():
    return Partida().ejecutar()
