import pygame
import random

import ui
from config import (
    ALTO, ANCHO, COLOR_TINTA, FPS,
)
from entidades.personajes_gfx import dibujar_personaje
from entidades.profesores.base import ProfesorBase
from escenarios import ESCENARIO_PABELLON_CENTRAL


PALABRAS_ACTIVIDAD = (
    "IMPRESORA",
    "MONOGRAFIA",
    "CARATULA",
    "EXPOSICION",
    "BIBLIOGRAFIA",
    "FOLLETO",
)
DURACION_MINIJUEGO = int(4.5 * FPS)
DURACION_DIALOGO = int(1.5 * FPS)


class ProfesorActividad(ProfesorBase):
    fase_actualizacion = "antes_camara"

    def __init__(self, piso, min_x, max_x, escenario=None):
        self.escenario = escenario or ESCENARIO_PABELLON_CENTRAL
        super().__init__(piso, min_x, max_x)
        self.x = (min_x + max_x) // 2
        self.y = self.escenario.obtener_y_piso(self.piso)
        self.vx = -1.0
        self.cd_actividad = 0
        self.en_minijuego = False
        self.palabra_actual = ""
        self.indice_letra = 0
        self.timer_minijuego = 0
        self.timer_dialogo = 0
        self.mensaje_accion = ""
        self.timer_mensaje_accion = 0
        self.fase_paso = 0.0

    def actualizar(self, contexto):
        if self.timer_mensaje_accion > 0:
            self.timer_mensaje_accion -= 1

        if self.cd_actividad > 0:
            self.cd_actividad -= 1

        if self.en_minijuego:
            if self.timer_dialogo > 0:
                self.timer_dialogo -= 1
                return
            self.timer_minijuego -= 1
            if self.timer_minijuego <= 0:
                self._finalizar_minijuego(contexto, completado=False)
            return

        jugador = contexto["jugador"]
        if (
            contexto.get("minijuego_activo", False)
            or contexto["apagon_activo"]
        ):
            return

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
        siguiente_x = self.x + self.vx
        self.fase_paso += 0.14
        if siguiente_x <= min_x:
            self.x = min_x
            self.vx = abs(self.vx)
        elif siguiente_x >= max_x:
            self.x = max_x
            self.vx = -abs(self.vx)
        else:
            self.x = siguiente_x
        if (
            self.cd_actividad == 0
            and contexto.get("cd_inmunidad_global", 0) == 0
            and contexto["estado_partida"] == "JUGANDO"
            and jugador.piso == self.piso
            and not jugador.en_escalera
            and not jugador.retenido
            and jugador.timer_hablando == 0
            and jugador.timer_abriendo == 0
            and jugador.timer_actividad == 0
            and abs(jugador.x - self.x) < 40
        ):
            self._iniciar_minijuego(contexto)

    def _iniciar_minijuego(self, contexto):
        self.en_minijuego = True
        sonidos = contexto.get("sonidos")
        if sonidos is not None:
            sonidos.reproducir("interaccion_profe")
        self.palabra_actual = random.choice(PALABRAS_ACTIVIDAD)
        self.indice_letra = 0
        self.timer_minijuego = DURACION_MINIJUEGO
        self.timer_dialogo = DURACION_DIALOGO
        self.timer_mensaje_accion = 0
        partida = contexto["partida"]
        partida.minijuego_activo = True
        partida.profesor_minijuego = self

    def manejar_evento(self, evento, contexto=None):
        if not self.en_minijuego or evento.type != pygame.KEYDOWN:
            return

        letra = getattr(evento, "unicode", "").upper()
        if (
            self.indice_letra < len(self.palabra_actual)
            and letra == self.palabra_actual[self.indice_letra]
        ):
            self.indice_letra += 1
            if contexto is not None:
                sonidos = contexto.get("sonidos")
                if sonidos is not None:
                    sonidos.reproducir("tecla_ok")
            if self.indice_letra == len(self.palabra_actual):
                if contexto is None:
                    raise RuntimeError("Falta el contexto para finalizar la actividad")
                self._finalizar_minijuego(contexto, completado=True)

    def _finalizar_minijuego(self, contexto, completado):
        partida = contexto["partida"]
        jugador = contexto["jugador"]
        partida.minijuego_activo = False
        partida.profesor_minijuego = None
        partida.cd_inmunidad_global = 90
        self.en_minijuego = False
        self.timer_minijuego = 0
        self.timer_dialogo = 0
        self.cd_actividad = 6 * FPS

        if completado:
            jugador.factor_velocidad = 1.30
            jugador.timer_mod_velocidad = 6 * FPS
            mensaje = "¡Actividad completada! +Velocidad 6s"
            contexto["mostrar_mensaje"](mensaje, 120)
        else:
            jugador.factor_velocidad = 0.65
            jugador.timer_mod_velocidad = 5 * FPS
            self.mensaje_accion = "*Envía correo pidiendo que se retire de su curso"
            self.timer_mensaje_accion = 120

    def dibujar(self, surf, contexto):
        dibujar_personaje(
            surf,
            int(self.x),
            int(self.y),
            escala=1.06 * 1.1,
            direccion=1 if self.vx >= 0 else -1,
            fase_paso=0.0 if (contexto["apagon_activo"] or self.en_minijuego) else self.fase_paso,
            piel=(224, 184, 150),
            color_pelo=(22, 20, 26),
            estilo_pelo="melena_lacia",
            color_camisa=(38, 40, 46),
            color_camisa_sec=(96, 102, 114),
            tipo_torso="polo_largo",
            color_pantalon=(62, 108, 174),
            lentes="rect",
            expresion="hablando" if self.en_minijuego else "feliz",
            accesorio_mano="portapapeles",
            rostro_frontal=True,
        )

        if self.en_minijuego and self.timer_dialogo > 0:
            ui.dibujar_globo_comic(
                surf,
                "Actividad joven",
                self.x,
                self.y - 68,
                color_borde=(22, 101, 52),
            )

        if self.timer_mensaje_accion > 0:
            ui.dibujar_globo_comic(
                surf,
                self.mensaje_accion,
                self.x,
                self.y - 68,
                color_borde=(22, 101, 52),
            )

    def dibujar_minijuego(self, surf):
        if self.timer_dialogo > 0:
            return

        ui.dibujar_velo_modal(surf)
        ancho_panel, alto_panel = 620, 250
        panel = pygame.Rect(
            (ANCHO - ancho_panel) // 2,
            (ALTO - alto_panel) // 2,
            ancho_panel,
            alto_panel,
        )
        pygame.draw.rect(surf, COLOR_TINTA, panel.move(5, 5), border_radius=4)
        pygame.draw.rect(surf, (252, 248, 238), panel, border_radius=4)
        pygame.draw.rect(surf, COLOR_TINTA, panel, 3, border_radius=4)

        cabecera = pygame.Rect(panel.x + 3, panel.y + 3, panel.width - 6, 43)
        pygame.draw.rect(surf, (26, 95, 74), cabecera)
        titulo = ui.f_ui.render("PRÁCTICA CALIFICADA — SIN IA", True, (252, 248, 238))
        surf.blit(titulo, titulo.get_rect(center=cabecera.center))
        pygame.draw.line(
            surf, (190, 75, 65), (panel.x + 38, panel.y + 48),
            (panel.x + 38, panel.bottom - 12), 2,
        )
        for y_linea in range(panel.y + 58, panel.bottom - 20, 27):
            pygame.draw.line(
                surf, (215, 228, 242),
                (panel.x + 48, y_linea), (panel.right - 14, y_linea), 1,
            )

        letras = [
            ui.f_titulo.render(
                letra,
                True,
                (26, 95, 74)
                if indice < self.indice_letra
                else (25, 30, 40)
                if indice == self.indice_letra
                else (145, 145, 145),
            )
            for indice, letra in enumerate(self.palabra_actual)
        ]
        ancho_palabra = sum(letra.get_width() for letra in letras)
        x_letra = ANCHO // 2 - ancho_palabra // 2
        cursor_visible = (
            (DURACION_MINIJUEGO - self.timer_minijuego) // 18
        ) % 2 == 0
        for indice, letra in enumerate(letras):
            surf.blit(letra, (x_letra, panel.y + 88))
            if indice == self.indice_letra and cursor_visible:
                ancho_cursor = min(
                    ui.f_titulo.size("_")[0], max(12, letra.get_width() - 2)
                )
                x_cursor = x_letra + (letra.get_width() - ancho_cursor) // 2
                pygame.draw.line(
                    surf,
                    (26, 95, 74),
                    (x_cursor, panel.y + 134),
                    (x_cursor + ancho_cursor, panel.y + 134),
                    3,
                )
            x_letra += letra.get_width()

        barra = pygame.Rect(ANCHO // 2 - 210, panel.y + 205, 420, 18)
        pygame.draw.rect(surf, (220, 220, 215), barra)
        progreso = max(0, self.timer_minijuego / DURACION_MINIJUEGO)
        pygame.draw.rect(
            surf,
            (26, 95, 74),
            (barra.x, barra.y, int(barra.width * progreso), barra.height),
        )
        pygame.draw.rect(surf, COLOR_TINTA, barra, 2)
        instruccion = ui.f_peq.render(
            "[TECLEA LA PALABRA EN TU TECLADO]", True, (26, 95, 74)
        )
        surf.blit(
            instruccion,
            instruccion.get_rect(center=(panel.centerx, panel.y + 237)),
        )
