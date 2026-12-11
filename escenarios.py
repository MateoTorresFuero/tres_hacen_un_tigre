import random
from copy import copy

from config import ALTO, ANCHO, COLOR_FONDO_VENTANA, COLOR_TINTA


class Escenario:
    def __init__(
        self,
        id,
        nombre,
        pisos_y=None,
        limites_piso=None,
        escaleras=None,
        nombres_pisos=None,
        puerta_bloqueada=None,
        impresora=None,
        caja_luz=None,
        hoja_curso=None,
        tema_visual=None,
        altura_piso=180,
        estudiantes=None,
        inicio_estudiantes=None,
        limites_movimiento_estudiantes=None,
        profesores_patrulla=None,
        profesores_actividad=None,
        camara=None,
        profesor_pokemon=None,
        inicio_jugador=None,
        limites_profesor_historia=None,
        margen_inicio_estudiante=45,
        puertas_aula=None,
        camaras=None,
        etiqueta_destino: str = "IMPRESIONES",
        frases_rumor: list[str] | None = None,
        frase_jugador: str = "El profesor dijo que el trabajo se entrega impreso",
    ):
        self.id = id
        self.nombre = nombre
        if pisos_y is None:
            pisos_y = [ALTO - 40, ALTO - 220, ALTO - 400]
        if limites_piso is None:
            limites_piso = [(35, ANCHO - 35)] * len(pisos_y)
        elif isinstance(limites_piso, dict):
            limites_piso = [
                limites_piso[piso] for piso in range(len(pisos_y))
            ]
        if escaleras is None:
            escaleras = [
                {"x": 210, "piso_inferior": 0, "piso_superior": 1},
                {"x": 750, "piso_inferior": 1, "piso_superior": 2},
            ]
        self.pisos_y = list(pisos_y)
        self.nombres_pisos = list(nombres_pisos or [])
        self.limites_piso = list(limites_piso)
        self.altura_piso = altura_piso
        self.escaleras = [
            {
                **escalera,
                "y_inferior": self.obtener_y_piso(escalera["piso_inferior"]),
                "y_superior": self.obtener_y_piso(escalera["piso_superior"]),
            }
            for escalera in escaleras
        ]
        self.puerta_bloqueada = puerta_bloqueada
        self.impresora = impresora
        self.etiqueta_destino = etiqueta_destino
        self.frases_rumor = frases_rumor
        self.frase_jugador = frase_jugador
        self.caja_luz = caja_luz
        self.hoja_curso = hoja_curso
        self.tema_visual = tema_visual or {}
        self.estudiantes = list(estudiantes or [])
        self.inicio_estudiantes = list(inicio_estudiantes or [])
        self.limites_movimiento_estudiantes = list(
            limites_movimiento_estudiantes or limites_piso
        )
        self.profesores_patrulla = list(profesores_patrulla or [])
        self.profesores_actividad = list(profesores_actividad or [])
        self.camara = camara
        self.camaras = camaras
        self.profesor_pokemon = profesor_pokemon
        self.inicio_jugador = inicio_jugador or (
            0, self.limites_piso[0][0] + 85
        )
        self.limites_profesor_historia = limites_profesor_historia or (
            self.limites_piso[-1][0] + 25,
            self.limites_piso[-1][1] - 25,
        )
        self.margen_inicio_estudiante = margen_inicio_estudiante
        self.puertas_aula = [dict(puerta) for puerta in (puertas_aula or [])]

    def obtener_camaras(self):
        if self.camaras is not None:
            return list(self.camaras)
        if self.camara is None:
            return []
        if (
            isinstance(self.camara, list)
            and self.camara
            and isinstance(self.camara[0], (list, tuple, dict))
        ):
            return list(self.camara)
        return [self.camara]

    def obtener_y_piso(self, piso):
        return self.pisos_y[piso]

    def obtener_entrada_lateral(self, piso_excluido):
        pisos_validos = [
            piso for piso in range(len(self.pisos_y)) if piso != piso_excluido
        ]
        if len(self.pisos_y) == 1:
            nuevo_piso = 0
        elif not pisos_validos:
            raise ValueError("No hay otro piso disponible para la entrada lateral")
        else:
            nuevo_piso = random.choice(pisos_validos)
        min_x, max_x = self.limites_piso[nuevo_piso]
        x_inicio, direccion_entrada = random.choice(
            [(min_x - 10, 1), (max_x + 10, -1)]
        )
        return nuevo_piso, x_inicio, direccion_entrada

    def obtener_escaleras_en_piso(self, piso):
        return [
            escalera
            for escalera in self.escaleras
            if piso in (escalera["piso_inferior"], escalera["piso_superior"])
        ]

    def obtener_siguiente_escalera(self, piso_actual, piso_destino, x_actual):
        distancias = {piso_destino: 0}
        pendientes = [piso_destino]
        while pendientes:
            piso = pendientes.pop(0)
            for escalera in self.obtener_escaleras_en_piso(piso):
                vecino = (
                    escalera["piso_superior"]
                    if escalera["piso_inferior"] == piso
                    else escalera["piso_inferior"]
                )
                if vecino not in distancias:
                    distancias[vecino] = distancias[piso] + 1
                    pendientes.append(vecino)
        distancia_actual = distancias.get(piso_actual)
        if distancia_actual is None or distancia_actual == 0:
            return None

        candidatas = []
        for escalera in self.obtener_escaleras_en_piso(piso_actual):
            otro_piso = (
                escalera["piso_superior"]
                if escalera["piso_inferior"] == piso_actual
                else escalera["piso_inferior"]
            )
            if distancias.get(otro_piso, float("inf")) < distancia_actual:
                candidatas.append((abs(escalera["x"] - x_actual), escalera, otro_piso))
        if not candidatas:
            return None
        _, escalera, otro_piso = min(candidatas, key=lambda candidata: candidata[0])
        return {**escalera, "piso_destino": otro_piso}

    def hay_bloqueo_entre(self, piso, x1, x2, puerta_abierta):
        puerta = self.puerta_bloqueada
        if puerta is None or puerta_abierta or puerta["piso"] != piso:
            return False
        return min(x1, x2) < puerta["x"] < max(x1, x2)


ESCENARIO_PABELLON_CENTRAL = Escenario(
    id="edificio_principal",
    nombre="Pabellón Central",
    etiqueta_destino="IMPRESIONES",
    pisos_y=[ALTO - 40, ALTO - 220, ALTO - 400],
    nombres_pisos=[
        "PISO 1: Tienda y Caja Eléctrica",
        "PISO 2: Puerta Cerrada y Cámara",
        "PISO 3: Pasillo y Hoja del Curso",
    ],
    limites_piso=[(35, ANCHO - 35)] * 3,
    escaleras=[
        {"x": 210, "piso_inferior": 0, "piso_superior": 1},
        {"x": 750, "piso_inferior": 1, "piso_superior": 2},
    ],
    puerta_bloqueada={
        "piso": 1,
        "x": 480,
        "timer_abrir": 90,
        "margen_jugador": 20,
        "margen_entidad": 24,
    },
    impresora={"piso": 0, "x": 85, "rango_x": (45, 125)},
    caja_luz={"piso": 0, "x": 885},
    hoja_curso={"piso": 2, "x": 90},
    altura_piso=180,
    tema_visual={
        "fondo": COLOR_FONDO_VENTANA,
        "pared": (230, 225, 210),
        "suelo": COLOR_TINTA,
        "escalera": (165, 130, 95),
        "tienda": (255, 220, 120),
        "texto": (110, 110, 120),
        "puerta_pared": (95, 85, 80),
        "puerta": (150, 100, 60),
        "puerta_abierta": (180, 210, 180),
        "picaporte": (240, 200, 50),
        "caja_luz": (240, 210, 70),
        "papel": (255, 255, 255),
    },
    estudiantes=[
        (0, None), (0, None), (0, None), (0, None),
        (1, "IZQ"), (1, "IZQ"), (1, "DER"), (1, "DER"),
        (2, None), (2, None), (2, None), (2, None),
    ],
    inicio_estudiantes=[
        (180, ANCHO - 100),
        (80, ANCHO - 80),
        (150, ANCHO - 130),
    ],
    limites_movimiento_estudiantes=[
        (160, ANCHO - 60),
        (60, ANCHO - 60),
        (150, ANCHO - 60),
    ],
    profesores_patrulla=[
        (0, 175, ANCHO - 75),
        (1, 60, 480 - 35),
        (2, 150, ANCHO - 60),
    ],
    profesores_actividad=[
        (0, 560, 850),
        (1, 510, 900),
        (2, 150, 820),
    ],
    camara=(1, 615, 480 + 25, 730),
    profesor_pokemon=(2, 120, 820),
    inicio_jugador=(0, 120),
    limites_profesor_historia=(150, ANCHO - 60),
)

ESCENARIO_NIVEL3 = copy(ESCENARIO_PABELLON_CENTRAL)
ESCENARIO_NIVEL3.caja_luz = {"piso": 1, "x": 320}

ESCENARIO_PABELLON_AULAS = Escenario(
    id="pabellon_aulas",
    nombre="Pabellón de Aulas",
    etiqueta_destino="IMPRESIONES",
    pisos_y=ESCENARIO_PABELLON_CENTRAL.pisos_y,
    nombres_pisos=ESCENARIO_PABELLON_CENTRAL.nombres_pisos,
    limites_piso=ESCENARIO_PABELLON_CENTRAL.limites_piso,
    escaleras=ESCENARIO_PABELLON_CENTRAL.escaleras,
    puerta_bloqueada=dict(ESCENARIO_PABELLON_CENTRAL.puerta_bloqueada),
    impresora=dict(ESCENARIO_PABELLON_CENTRAL.impresora),
    caja_luz={"piso": 1, "x": 430},
    hoja_curso=dict(ESCENARIO_PABELLON_CENTRAL.hoja_curso),
    altura_piso=ESCENARIO_PABELLON_CENTRAL.altura_piso,
    tema_visual=dict(ESCENARIO_PABELLON_CENTRAL.tema_visual),
    estudiantes=ESCENARIO_PABELLON_CENTRAL.estudiantes,
    inicio_estudiantes=ESCENARIO_PABELLON_CENTRAL.inicio_estudiantes,
    limites_movimiento_estudiantes=(
        ESCENARIO_PABELLON_CENTRAL.limites_movimiento_estudiantes
    ),
    profesores_patrulla=ESCENARIO_PABELLON_CENTRAL.profesores_patrulla,
    profesores_actividad=ESCENARIO_PABELLON_CENTRAL.profesores_actividad,
    camara=ESCENARIO_PABELLON_CENTRAL.camara,
    profesor_pokemon=ESCENARIO_PABELLON_CENTRAL.profesor_pokemon,
    inicio_jugador=ESCENARIO_PABELLON_CENTRAL.inicio_jugador,
    limites_profesor_historia=(
        ESCENARIO_PABELLON_CENTRAL.limites_profesor_historia
    ),
    margen_inicio_estudiante=(
        ESCENARIO_PABELLON_CENTRAL.margen_inicio_estudiante
    ),
    puertas_aula=[
        {"piso": 0, "x": 630, "etiqueta": "101"},
        {"piso": 1, "x": 360, "etiqueta": "201"},
        {"piso": 2, "x": 150, "etiqueta": "301"},
        {"piso": 2, "x": 645, "etiqueta": "302"},
    ],
)

ESCENARIO_FACULTAD = Escenario(
    id="facultad",
    nombre="Pabellón de Facultad",
    etiqueta_destino="IMPRESIONES",
    pisos_y=[ALTO - 35, ALTO - 170, ALTO - 305, ALTO - 440],
    nombres_pisos=[
        "PISO 1: Laboratorios y Tienda",
        "PISO 2: Agrupaciones y Hoja del Curso",
        "PISO 3: Investigación y Caja Eléctrica",
        "PISO 4: Aulas 401–404 y Zona Restringida",
    ],
    limites_piso=[(35, ANCHO - 35)] * 4,
    escaleras=[
        {"x": 285, "piso_inferior": 0, "piso_superior": 1},
        {"x": 115, "piso_inferior": 1, "piso_superior": 2},
        {"x": 865, "piso_inferior": 2, "piso_superior": 3},
    ],
    puerta_bloqueada={
        "piso": 3,
        "x": 810,
        "timer_abrir": 90,
        "margen_jugador": 20,
        "margen_entidad": 24,
    },
    impresora={"piso": 0, "x": 850, "rango_x": (795, 905)},
    hoja_curso={"piso": 1, "x": 875},
    caja_luz={"piso": 2, "x": 745},
    altura_piso=135,
    tema_visual=dict(ESCENARIO_PABELLON_CENTRAL.tema_visual),
    estudiantes=[
        (0, None), (0, None), (0, None), (0, None),
        (1, None), (1, None), (1, None),
        (2, None), (2, None), (2, None),
        (3, "IZQ"), (3, "IZQ"), (3, "DER"), (3, "DER"),
    ],
    inicio_estudiantes=[(60, ANCHO - 60)] * 4,
    limites_movimiento_estudiantes=[(60, ANCHO - 60)] * 4,
    profesores_patrulla=[
        (0, 60, ANCHO - 60),
        (1, 60, ANCHO - 60),
        (2, 60, ANCHO - 60),
        (3, 60, 790),
    ],
    profesores_actividad=[
        (1, 300, 750),
        (2, 250, 780),
    ],
    camara=(0, 650, 540, 760),
    profesor_pokemon=(3, 60, 790),
    inicio_jugador=(0, 760),
    limites_profesor_historia=(60, ANCHO - 60),
    puertas_aula=[
        {"piso": 0, "x": 145, "etiqueta": "LAB 1"},
        {"piso": 0, "x": 500, "etiqueta": "LAB 2"},
        {"piso": 1, "x": 225, "etiqueta": "CEC"},
        {"piso": 1, "x": 510, "etiqueta": "ACECOM"},
        {"piso": 2, "x": 160, "etiqueta": "GREIC"},
        {"piso": 2, "x": 510, "etiqueta": "SALA 5"},
        {"piso": 3, "x": 140, "etiqueta": "401"},
        {"piso": 3, "x": 325, "etiqueta": "402"},
        {"piso": 3, "x": 510, "etiqueta": "403"},
        {"piso": 3, "x": 695, "etiqueta": "404"},
    ],
)

ESCENARIO_TUTORIAL = Escenario(
    id="tutorial",
    nombre="Pasillo Introductorio",
    pisos_y=[420],
    limites_piso={0: (50, 910)},
    escaleras=[],
    impresora={
        "piso": 0,
        "x": 120,
        "x_min": 65,
        "x_max": 175,
        "etiqueta": "IMPRESIONES",
    },
    etiqueta_destino="IMPRESIONES",
    inicio_jugador=(0, 170),
    inicio_estudiantes=[(50, 910)],
    puertas_aula=[{"piso": 0, "x": 480, "etiqueta": "AULA 1"}],
    caja_luz={"piso": 0, "x": 850},
    camaras=[],
    puerta_bloqueada=None,
    hoja_curso=None,
    altura_piso=160,
    tema_visual={"fondo": COLOR_FONDO_VENTANA},
)

ESCENARIO_R3 = Escenario(
    id="r3",
    nombre="Centro de Investigación R3",
    pisos_y=[510, 290],
    limites_piso={0: (50, 910), 1: (50, 910)},
    escaleras=[{"x": 240, "piso_inferior": 0, "piso_superior": 1}],
    estudiantes=[(0, None)] * 4 + [(1, None)] * 4,
    inicio_estudiantes=[(50, 910), (50, 910)],
    profesores_patrulla=[(0, 110, 830), (1, 100, 680)],
    inicio_jugador=(0, 150),
    impresora={"piso": 1, "x": 825, "x_min": 755, "x_max": 890},
    etiqueta_destino="BIBLIOTECA",
    frases_rumor=["¡El profe sacará preguntas del Joyanes!"],
    frase_jugador="¡El profe sacará preguntas del Joyanes!",
    camaras=[
        (0, 500, 380, 620),
        (1, 530, 410, 650),
    ],
    caja_luz={"piso": 1, "x": 360},
    puertas_aula=[
        {"piso": 0, "x": 125, "etiqueta": "R3-01"},
        {"piso": 0, "x": 790, "etiqueta": "LAB"},
        {"piso": 1, "x": 125, "etiqueta": "R3-02"},
    ],
    puerta_bloqueada=None,
    hoja_curso=None,
    tema_visual={"fondo": COLOR_FONDO_VENTANA},
)
