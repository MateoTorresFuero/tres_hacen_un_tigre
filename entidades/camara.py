import pygame

from config import ALTO, ANCHO, COLOR_CAMARA_ON, COLOR_ROJO
from escenarios import ESCENARIO_PABELLON_CENTRAL


class CamaraSeguridad:
    def __init__(self, piso, x, min_x, max_x, escenario=None):
        self.escenario = escenario or ESCENARIO_PABELLON_CENTRAL
        self.piso = piso
        self.x = x
        self.y = (
            self.escenario.obtener_y_piso(piso)
            - self.escenario.altura_piso
            + 22
        )
        self.min_x = min_x
        self.max_x = max_x
        self.activa = True
        self.timer = 180
        self.cd_falta = 0

    def actualizar(self, apagon_activo):
        if self.cd_falta > 0:
            self.cd_falta -= 1
        if apagon_activo:
            return
        self.timer -= 1
        if self.timer <= 0:
            self.activa = not self.activa
            self.timer = 180 if self.activa else 150

    def dibujar(self, surf, apagon_activo):
        if self.activa and not apagon_activo:
            s_cam = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            y_suelo = self.escenario.obtener_y_piso(self.piso)
            pygame.draw.polygon(s_cam, COLOR_CAMARA_ON, [(self.x, self.y + 8), (self.min_x, y_suelo), (self.max_x, y_suelo)])
            surf.blit(s_cam, (0, 0))
        color_c = COLOR_ROJO if (self.activa and not apagon_activo) else (120, 120, 130)
        pygame.draw.rect(surf, (50, 55, 65), (self.x - 10, self.y, 20, 12), border_radius=3)
        pygame.draw.circle(surf, color_c, (self.x, self.y + 6), 4)
