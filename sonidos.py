import os
import sys

import pygame


class GestorSonidos:
    VOLUMENES = {
        "apagon_off": 0.70,
        "apagon_on": 0.70,
        "puerta_abrir": 0.55,
        "paso_escalera": 0.25,
        "alerta_falta": 0.70,
        "pokemon_persecucion": 0.70,
        "pokeball_lanzar": 0.70,
        "interaccion_profe": 0.55,
        "tecla_ok": 0.35,
        "puerta_aula": 0.42,
        "rumor_murmullo": 0.45,
        "rumor_convencido": 0.55,
    }

    def __init__(self):
        self.sonidos = {}
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init()
        except (pygame.error, OSError):
            return

        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        directorio = os.path.join(base_dir, "assets", "sonidos")
        for nombre, volumen in self.VOLUMENES.items():
            ruta = os.path.join(directorio, f"{nombre}.wav")
            if not os.path.isfile(ruta):
                continue
            try:
                sonido = pygame.mixer.Sound(ruta)
            except (pygame.error, OSError):
                continue
            sonido.set_volume(volumen)
            self.sonidos[nombre] = sonido

    def reproducir(self, nombre_sonido):
        sonido = self.sonidos.get(nombre_sonido)
        if sonido is not None:
            try:
                sonido.play()
            except pygame.error:
                pass
