from abc import ABC, abstractmethod


class ProfesorBase(ABC):
    fase_actualizacion = "despues_camara"

    def __init__(self, piso, min_x, max_x):
        self.piso = piso
        self.min_x = min_x
        self.max_x = max_x
        self.x = 0
        self.y = 0
        self.vx = 0

    @abstractmethod
    def actualizar(self, contexto):
        pass

    @abstractmethod
    def dibujar(self, surf, contexto):
        pass

    def manejar_evento(self, evento, contexto=None):
        pass
