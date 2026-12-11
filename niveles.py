import random

from entidades.camara import CamaraSeguridad
from entidades.estudiante import Estudiante
from entidades.profesores.actividad import ProfesorActividad
from entidades.profesores.base import ProfesorBase
from entidades.profesores.historia import ProfesorHistoria
from entidades.profesores.patrulla import ProfesorPatrulla
from entidades.profesores.pokemon import ProfesorPokemon
from escenarios import (
    ESCENARIO_TUTORIAL,
    ESCENARIO_PABELLON_CENTRAL,
    ESCENARIO_NIVEL3,
    ESCENARIO_PABELLON_AULAS,
    ESCENARIO_R3,
    ESCENARIO_FACULTAD,
)


def crear_entidades_actuales(
    escenario=ESCENARIO_PABELLON_CENTRAL,
    incluir_profesor_historia=False,
    ubicacion_profesor_actividad=None,
):
    estudiantes = [
        Estudiante(piso, lado, escenario)
        for piso, lado in escenario.estudiantes
    ]
    patrullas = [
        ProfesorPatrulla(piso, min_x, max_x, escenario)
        for piso, min_x, max_x in escenario.profesores_patrulla
    ]
    profesores: list[ProfesorBase] = list(patrullas)
    if incluir_profesor_historia:
        profesores.append(ProfesorHistoria(escenario))
    if ubicacion_profesor_actividad is not None:
        profesores.append(
            ProfesorActividad(*ubicacion_profesor_actividad, escenario=escenario)
        )
    camaras = []
    for configuracion in escenario.obtener_camaras():
        if isinstance(configuracion, dict):
            camaras.append(
                CamaraSeguridad(**configuracion, escenario=escenario)
            )
        else:
            camaras.append(
                CamaraSeguridad(*configuracion, escenario=escenario)
            )
    return {
        "estudiantes": estudiantes,
        "profesores": profesores,
        "camaras": camaras,
    }


def crear_entidades_nivel1(escenario=ESCENARIO_TUTORIAL):
    estudiantes = []
    for x in (280, 420, 610, 760):
        estudiante = Estudiante(0, escenario=escenario)
        estudiante.x = x
        estudiantes.append(estudiante)
    return {
        "estudiantes": estudiantes,
        "profesores": [ProfesorPatrulla(0, 310, 830, escenario)],
        "camaras": [],
    }


def crear_entidades_nivel2(escenario=ESCENARIO_R3):
    entidades = crear_entidades_actuales(escenario, incluir_profesor_historia=True)
    posiciones_estudiantes = (200, 390, 580, 740, 180, 420, 590, 710)
    for estudiante, x in zip(entidades["estudiantes"], posiciones_estudiantes):
        estudiante.x = x
    for profesor in entidades["profesores"]:
        if isinstance(profesor, ProfesorHistoria):
            profesor.x = 620
            profesor.y = escenario.obtener_y_piso(1)
    return entidades


def crear_entidades_nivel3(escenario=ESCENARIO_PABELLON_CENTRAL):
    ubicacion = random.choice(escenario.profesores_actividad)
    entidades = crear_entidades_actuales(
        escenario,
        incluir_profesor_historia=True,
        ubicacion_profesor_actividad=ubicacion,
    )
    for profesor in entidades["profesores"]:
        if isinstance(profesor, ProfesorHistoria):
            profesor.piso = 2
            profesor.x = 650
            profesor.y = escenario.obtener_y_piso(2)
    return entidades


def crear_entidades_nivel4(escenario=ESCENARIO_PABELLON_AULAS):
    entidades = crear_entidades_actuales(escenario)
    limites_patrullas = ((175, 885), (60, 445), (60, 900))
    for profesor in entidades["profesores"]:
        if isinstance(profesor, ProfesorPatrulla):
            profesor.min_x, profesor.max_x = limites_patrullas[profesor.piso]

    ubicacion_actividad = random.choice(
        ((0, 560, 850), (1, 510, 900), (2, 120, 820))
    )
    entidades["profesores"].append(
        ProfesorActividad(*ubicacion_actividad, escenario=escenario)
    )

    profesor_pokemon = ProfesorPokemon(2, 60, 900, escenario=escenario)
    profesor_pokemon.x = 450
    entidades["profesores"].append(profesor_pokemon)
    return entidades


def crear_entidades_nivel5(escenario=ESCENARIO_FACULTAD):
    posiciones_estudiantes = (
        (130, 340, 530, 710),
        (160, 360, 560, 780),
        (140, 350, 540, 790),
        (160, 380, 610),
    )
    estudiantes = []
    for piso, posiciones in enumerate(posiciones_estudiantes):
        for x in posiciones:
            estudiante = Estudiante(piso, escenario=escenario)
            estudiante.x = x
            estudiantes.append(estudiante)

    limites_patrullas = (
        (110, 740),
        (140, 810),
        (130, 810),
        (90, 750),
    )
    profesores: list[ProfesorBase] = [
        ProfesorPatrulla(piso, min_x, max_x, escenario)
        for piso, (min_x, max_x) in enumerate(limites_patrullas)
    ]

    profesor_pokemon = ProfesorPokemon(1, escenario=escenario)
    profesor_pokemon.x = 450
    profesores.append(profesor_pokemon)

    profesores.append(ProfesorActividad(2, 200, 680, escenario=escenario))

    profesor_historia = ProfesorHistoria(escenario)
    profesor_historia.x = 500
    profesores.append(profesor_historia)

    return {
        "estudiantes": estudiantes,
        "profesores": profesores,
        "camaras": [
            CamaraSeguridad(*configuracion, escenario=escenario)
            for configuracion in escenario.obtener_camaras()
        ],
    }


NIVELES = {
    1: {
        "numero": 1,
        "nombre": "Nivel 1: El Primer Rumor",
        "duracion": 45,
        "meta_dinero": 10,
        "escenario": ESCENARIO_TUTORIAL,
        "factory_entidades": crear_entidades_nivel1,
    },
    2: {
        "numero": 2,
        "nombre": "Nivel 2: Preguntas del Joyanes",
        "duracion": 60,
        "meta_dinero": 20,
        "escenario": ESCENARIO_R3,
        "factory_entidades": crear_entidades_nivel2,
    },
    3: {
        "numero": 3,
        "nombre": "Nivel 3: Actividad en Clase",
        "duracion": 75,
        "meta_dinero": 30,
        "escenario": ESCENARIO_NIVEL3,
        "factory_entidades": crear_entidades_nivel3,
    },
    4: {
        "numero": 4,
        "nombre": "Nivel 4: ¡Te Elijo a Ti!",
        "duracion": 75,
        "meta_dinero": 30,
        "escenario": ESCENARIO_PABELLON_AULAS,
        "factory_entidades": crear_entidades_nivel4,
    },
    5: {
        "numero": 5,
        "nombre": "Nivel 5: Caos en la Facultad",
        "duracion": 100,
        "meta_dinero": 40,
        "escenario": ESCENARIO_FACULTAD,
        "factory_entidades": crear_entidades_nivel5,
    },
}
