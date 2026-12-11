import pygame
import random

import ui
from config import (
    ALTO, ANCHO, COLOR_PROFE_ACT, COLOR_TINTA, COLOR_VERDE, FPS,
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
            self.x,
            self.y,
            escala=1.06,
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
            frase = ui.f_ui.render("Actividad joven", True, COLOR_PROFE_ACT)
            caja = frase.get_rect(center=(int(self.x), int(self.y) - 108)).inflate(20, 12)
            caja.clamp_ip(surf.get_rect())
            pygame.draw.rect(surf, (255, 255, 255), caja, border_radius=6)
            pygame.draw.rect(surf, COLOR_PROFE_ACT, caja, 2, border_radius=6)
            surf.blit(frase, frase.get_rect(center=caja.center))

        if self.timer_mensaje_accion > 0:
            lineas = []
            linea = ""
            for palabra in self.mensaje_accion.split():
                candidata = f"{linea} {palabra}".strip()
                if linea and ui.f_peq.size(candidata)[0] > 340:
                    lineas.append(linea)
                    linea = palabra
                else:
                    linea = candidata
            if linea:
                lineas.append(linea)
            textos = [ui.f_peq.render(linea, True, COLOR_TINTA) for linea in lineas]
            ancho = max(texto.get_width() for texto in textos) + 20
            alto = len(textos) * 18 + 10
            centro_x = max(ancho // 2 + 5, min(surf.get_width() - ancho // 2 - 5, int(self.x)))
            arriba = max(5, int(self.y) - 102 - alto)
            caja = pygame.Rect(centro_x - ancho // 2, arriba, ancho, alto)
            pygame.draw.rect(surf, (255, 255, 255), caja, border_radius=6)
            pygame.draw.rect(surf, COLOR_PROFE_ACT, caja, 2, border_radius=6)
            for indice, texto in enumerate(textos):
                surf.blit(texto, texto.get_rect(center=(centro_x, arriba + 5 + indice * 18 + 7)))

    def dibujar_minijuego(self, surf):
        if self.timer_dialogo > 0:
            return

        ancho_panel, alto_panel = 600, 205
        panel = pygame.Rect(
            (ANCHO - ancho_panel) // 2,
            (ALTO - alto_panel) // 2,
            ancho_panel,
            alto_panel,
        )
        pygame.draw.rect(surf, (255, 255, 255), panel, border_radius=10)
        pygame.draw.rect(surf, COLOR_PROFE_ACT, panel, 3, border_radius=10)

        titulo = ui.f_ui.render(
            "Escriba la palabra sin usar IA", True, COLOR_PROFE_ACT
        )
        surf.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, panel.y + 22))

        letras = [
            ui.f_titulo.render(
                letra,
                True,
                COLOR_VERDE if indice < self.indice_letra else (145, 145, 145),
            )
            for indice, letra in enumerate(self.palabra_actual)
        ]
        ancho_palabra = sum(letra.get_width() for letra in letras)
        x_letra = ANCHO // 2 - ancho_palabra // 2
        for letra in letras:
            surf.blit(letra, (x_letra, panel.y + 62))
            x_letra += letra.get_width()

        barra = pygame.Rect(ANCHO // 2 - 210, panel.y + 145, 420, 16)
        pygame.draw.rect(surf, (210, 210, 210), barra, border_radius=5)
        progreso = max(0, self.timer_minijuego / DURACION_MINIJUEGO)
        pygame.draw.rect(
            surf,
            COLOR_PROFE_ACT,
            (barra.x, barra.y, int(barra.width * progreso), barra.height),
            border_radius=5,
        )
