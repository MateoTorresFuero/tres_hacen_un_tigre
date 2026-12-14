import os
import re
import sys
import pygame
from PIL import Image, ImageSequence

from assets_loader import assets_loader
from config import (
    ALTO, ANCHO, COLOR_AMBAR, COLOR_CAMARA_ON, COLOR_PAPEL, COLOR_ROJO,
    COLOR_RUMOR, COLOR_TINTA, COLOR_VERDE, FPS, MAX_FALTAS,
)

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
AUDIO_DIR = os.path.join(ASSETS_DIR, "audio")
_GIF_CACHE = {}
_inicio_gif_ms = 0
_VELO_MODAL = None

pantalla = None
reloj = None
f_titulo = None
f_sub = None
f_ui = None
f_peq = None
f_etiqueta_puerta = None


def inicializar_ui():
    global pantalla, reloj, f_titulo, f_sub, f_ui, f_peq, f_etiqueta_puerta
    pygame.init()
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
    except pygame.error:
        pass
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("¿Era Impreso?! — 3 Pisos (Sigilo)")
    reloj = pygame.time.Clock()
    f_titulo = pygame.font.SysFont("consolas", 36, bold=True)
    f_sub = pygame.font.SysFont("consolas", 20, bold=True)
    f_ui = pygame.font.SysFont("consolas", 17, bold=True)
    f_peq = pygame.font.SysFont("consolas", 13, bold=True)
    f_etiqueta_puerta = pygame.font.SysFont("consolas", 10, bold=True)
    return pantalla, reloj


def dibujar_globo_comic(
    pantalla,
    texto,
    x_emisor,
    y_emisor,
    color_borde=COLOR_TINTA,
    subtexto=None,
):
    fuente = f_peq or pygame.font.SysFont("consolas", 13, bold=True)
    fuente_subtexto = f_peq or fuente
    ancho_maximo = min(ANCHO - 80, 380)
    lineas = []
    linea = ""
    for palabra in texto.split():
        candidata = f"{linea} {palabra}".strip()
        if linea and fuente.size(candidata)[0] > ancho_maximo:
            lineas.append(linea)
            linea = palabra
        else:
            linea = candidata
    if linea:
        lineas.append(linea)

    alto_linea = fuente.get_linesize()
    alto_subtexto = fuente_subtexto.get_linesize() if subtexto else 0
    ancho_texto = max(
        [fuente.size(linea)[0] for linea in lineas]
        + ([fuente_subtexto.size(subtexto)[0]] if subtexto else [0])
    )
    ancho = min(ancho_maximo, ancho_texto + 24)
    alto = len(lineas) * alto_linea + alto_subtexto + 20
    centro_x = max(
        40 + ancho // 2,
        min(ANCHO - 40 - ancho // 2, int(x_emisor)),
    )
    caja = pygame.Rect(centro_x - ancho // 2, 0, ancho, alto)
    caja.bottom = max(40 + alto, min(ALTO - 40, int(y_emisor) - 10))
    cola_x = max(caja.left + 14, min(caja.right - 14, int(x_emisor)))
    punta_cola = (
        int(x_emisor),
        max(caja.bottom + 5, min(ALTO - 4, int(y_emisor))),
    )
    base_cola = [
        (cola_x - 10, caja.bottom - 1),
        (cola_x + 10, caja.bottom - 1),
    ]

    sombra_cola = [
        (base_cola[0][0] + 3, base_cola[0][1] + 3),
        (base_cola[1][0] + 3, base_cola[1][1] + 3),
        (punta_cola[0] + 3, punta_cola[1] + 3),
    ]
    pygame.draw.polygon(pantalla, COLOR_TINTA, sombra_cola)
    sombra = caja.move(3, 3)
    pygame.draw.rect(pantalla, COLOR_TINTA, sombra, border_radius=6)

    pygame.draw.polygon(pantalla, (252, 248, 238), [*base_cola, punta_cola])
    pygame.draw.rect(pantalla, (252, 248, 238), caja, border_radius=6)
    pygame.draw.rect(pantalla, COLOR_TINTA, caja, 3, border_radius=6)
    pygame.draw.line(pantalla, COLOR_TINTA, base_cola[0], punta_cola, 2)
    pygame.draw.line(pantalla, COLOR_TINTA, base_cola[1], punta_cola, 2)

    y_texto = caja.top + 9
    for linea in lineas:
        imagen = fuente.render(linea, True, COLOR_TINTA)
        pantalla.blit(
            imagen,
            imagen.get_rect(center=(caja.centerx, y_texto + alto_linea // 2)),
        )
        y_texto += alto_linea
    if subtexto:
        imagen_subtexto = fuente_subtexto.render(subtexto, True, (139, 90, 43))
        pantalla.blit(
            imagen_subtexto,
            imagen_subtexto.get_rect(
                center=(caja.centerx, y_texto + alto_subtexto // 2)
            ),
        )


def dibujar_banner_mensaje(pantalla, texto, tipo):
    colores_estado = {
        "preaviso": (217, 119, 6),
        "falta": (220, 38, 38),
        "positivo": (22, 101, 52),
    }
    color_estado = colores_estado[tipo]
    fuente = f_sub or pygame.font.SysFont("consolas", 20, bold=True)
    imagen = fuente.render(texto, True, COLOR_TINTA)
    caja = imagen.get_rect().inflate(34, 16)
    caja.midbottom = (ANCHO // 2, ALTO - 14)

    pygame.draw.rect(pantalla, COLOR_TINTA, caja.move(4, 4), border_radius=6)
    pygame.draw.rect(pantalla, (252, 248, 238), caja, border_radius=6)
    pygame.draw.rect(
        pantalla,
        color_estado,
        (caja.left + 4, caja.top + 4, 8, caja.height - 8),
        border_radius=2,
    )
    pygame.draw.rect(pantalla, COLOR_TINTA, caja, 3, border_radius=6)
    pantalla.blit(imagen, imagen.get_rect(center=(caja.centerx + 5, caja.centery)))


def dibujar_panel_locutor(pantalla, texto):
    panel = pygame.Rect(130, 75, 700, 150)
    pygame.draw.rect(pantalla, COLOR_TINTA, panel.move(4, 4), border_radius=8)
    pygame.draw.rect(pantalla, (252, 248, 238), panel, border_radius=8)
    pygame.draw.rect(pantalla, COLOR_TINTA, panel, 3, border_radius=8)

    retrato = pygame.Rect(panel.x + 18, panel.y + 14, 112, 122)
    pygame.draw.rect(pantalla, (233, 241, 232), retrato, border_radius=5)

    piel = (232, 188, 151)
    pelo = (48, 38, 34)
    pygame.draw.polygon(
        pantalla,
        (26, 95, 74),
        [
            (retrato.x + 15, retrato.y + 96),
            (retrato.x + 22, retrato.y + 72),
            (retrato.x + 38, retrato.y + 66),
            (retrato.x + 76, retrato.y + 66),
            (retrato.x + 92, retrato.y + 75),
            (retrato.x + 98, retrato.y + 96),
        ],
    )
    pygame.draw.rect(
        pantalla,
        piel,
        (retrato.x + 46, retrato.y + 57, 20, 20),
        border_radius=3,
    )
    pygame.draw.ellipse(
        pantalla, piel, (retrato.x + 34, retrato.y + 20, 44, 49)
    )
    pygame.draw.ellipse(
        pantalla, pelo, (retrato.x + 32, retrato.y + 13, 48, 30)
    )
    pygame.draw.polygon(
        pantalla,
        pelo,
        [
            (retrato.x + 34, retrato.y + 32),
            (retrato.x + 39, retrato.y + 20),
            (retrato.x + 49, retrato.y + 25),
            (retrato.x + 59, retrato.y + 18),
            (retrato.x + 72, retrato.y + 26),
            (retrato.x + 78, retrato.y + 37),
            (retrato.x + 69, retrato.y + 33),
            (retrato.x + 61, retrato.y + 38),
            (retrato.x + 51, retrato.y + 33),
            (retrato.x + 42, retrato.y + 39),
        ],
    )
    pygame.draw.arc(
        pantalla,
        COLOR_TINTA,
        (retrato.x + 27, retrato.y + 8, 60, 67),
        3.14,
        6.28,
        4,
    )
    pygame.draw.rect(
        pantalla,
        COLOR_TINTA,
        (retrato.x + 27, retrato.y + 37, 10, 23),
        border_radius=3,
    )
    pygame.draw.rect(
        pantalla,
        COLOR_TINTA,
        (retrato.x + 77, retrato.y + 37, 10, 23),
        border_radius=3,
    )
    pygame.draw.circle(
        pantalla, COLOR_TINTA, (retrato.x + 47, retrato.y + 44), 2
    )
    pygame.draw.circle(
        pantalla, COLOR_TINTA, (retrato.x + 65, retrato.y + 44), 2
    )
    pygame.draw.line(
        pantalla,
        COLOR_TINTA,
        (retrato.x + 50, retrato.y + 56),
        (retrato.x + 62, retrato.y + 56),
        2,
    )
    pygame.draw.lines(
        pantalla,
        COLOR_TINTA,
        False,
        [
            (retrato.x + 31, retrato.y + 50),
            (retrato.x + 39, retrato.y + 64),
            (retrato.x + 51, retrato.y + 64),
        ],
        3,
    )
    pygame.draw.circle(
        pantalla, (220, 38, 38), (retrato.x + 52, retrato.y + 64), 4
    )
    pygame.draw.rect(
        pantalla,
        (26, 95, 74),
        (retrato.x + 17, retrato.y + 98, 78, 18),
        border_radius=3,
    )
    etiqueta = (f_peq or pygame.font.SysFont("consolas", 13, bold=True)).render(
        "LOCUTOR", True, (252, 248, 238)
    )
    pantalla.blit(
        etiqueta,
        etiqueta.get_rect(
            center=(retrato.centerx, retrato.y + 107)
        ),
    )
    pygame.draw.rect(pantalla, COLOR_TINTA, retrato, 2, border_radius=5)

    fuente = f_peq or pygame.font.SysFont("consolas", 13, bold=True)
    area = pygame.Rect(
        panel.x + 150, panel.y + 18, panel.width - 168, panel.height - 36
    )
    tokens = re.findall(r"\[[^\]]+\]|\s+|[^\s\[]+", texto)
    lineas = [[]]
    ancho_linea = 0
    for token in tokens:
        if token.isspace() and ancho_linea == 0:
            continue
        color = (29, 78, 216) if token.startswith("[") else COLOR_TINTA
        imagen = fuente.render(token, True, color)
        if ancho_linea + imagen.get_width() > area.width and ancho_linea:
            lineas.append([])
            ancho_linea = 0
            if token.isspace():
                continue
        lineas[-1].append((imagen, imagen.get_width()))
        ancho_linea += imagen.get_width()

    alto_linea = fuente.get_linesize() + 1
    y = area.y + max(0, (area.height - len(lineas) * alto_linea) // 2)
    for linea in lineas:
        x = area.x
        for imagen, ancho in linea:
            pantalla.blit(imagen, (x, y))
            x += ancho
        y += alto_linea


def dibujar_velo_modal(pantalla):
    global _VELO_MODAL
    if _VELO_MODAL is None or _VELO_MODAL.get_size() != pantalla.get_size():
        _VELO_MODAL = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        _VELO_MODAL.fill((0, 0, 0, 95))
    pantalla.blit(_VELO_MODAL, (0, 0))


def _blit_etiqueta_con_fondo(
    surf,
    texto,
    centro,
    color_tinta,
    color_fondo=(248, 246, 238, 210),
    grosor_borde=1,
    borde_inferior=None,
):
    placa = texto.get_rect(center=centro).inflate(8, 4)
    if borde_inferior is not None:
        placa.midbottom = (centro[0], borde_inferior)
    fondo = pygame.Surface(placa.size, pygame.SRCALPHA)
    fondo.fill(color_fondo)
    surf.blit(fondo, placa)
    color_borde = color_tinta if grosor_borde > 1 else (*color_tinta, 150)
    pygame.draw.rect(surf, color_borde, placa, grosor_borde)
    surf.blit(texto, texto.get_rect(center=placa.center))


def reiniciar_reloj_gif():
    global _inicio_gif_ms
    _inicio_gif_ms = pygame.time.get_ticks()


def precargar_gif(nombre_archivo):
    _cargar_gif(nombre_archivo, ANCHO - 72, ALTO - 72)


def reproducir_audio_estado(nombre_archivo, loop=True, volumen=0.65):
    reiniciar_reloj_gif()
    if not pygame.mixer.get_init():
        return
    ruta = os.path.join(AUDIO_DIR, nombre_archivo)
    if not os.path.exists(ruta):
        return
    try:
        pygame.mixer.music.load(ruta)
        pygame.mixer.music.set_volume(volumen)
        pygame.mixer.music.play(-1 if loop else 0)
        reiniciar_reloj_gif()
    except pygame.error:
        pass


def detener_audio_estado():
    if not pygame.mixer.get_init():
        return
    try:
        pygame.mixer.music.stop()
    except pygame.error:
        pass


def dibujar_escenario(surf, contexto):
    escenario = contexto["escenario"]
    jugador = contexto["jugador"]
    cd_luz = contexto["cd_luz"]
    hoja_usada = contexto["hoja_usada"]
    apagon_timer = contexto["apagon_timer"]
    puerta_abierta = contexto["puerta_abierta"]
    tema = escenario.tema_visual
    color_fondo = tema.get("fondo", COLOR_PAPEL)
    color_pared = tema.get("pared", (230, 225, 210))
    color_suelo = tema.get("suelo", COLOR_TINTA)
    color_tinta = tema.get("tinta", COLOR_TINTA)
    altura_piso = escenario.altura_piso
    surf.fill(color_fondo)
    x_izq = 35
    x_der = ANCHO - 35

    for piso, y_suelo in enumerate(escenario.pisos_y):
        x_inicio, x_fin = x_izq, x_der
        nombre_pared = (
            "pared_r3_tile.png" if escenario.id == "r3" else "pared_uni_tile.png"
        )
        pared = assets_loader.load(nombre_pared)
        alto_pared = altura_piso - 15
        rect_pared = (
            x_inicio,
            y_suelo - alto_pared,
            x_fin - x_inicio,
            alto_pared,
        )
        if pared is None:
            pygame.draw.rect(surf, color_pared, rect_pared)
        else:
            ancho_tile = max(
                1, round(pared.get_width() * alto_pared / pared.get_height())
            )
            tile = assets_loader.load(nombre_pared, (ancho_tile, alto_pared))
            if tile is None:
                pygame.draw.rect(surf, color_pared, rect_pared)
            else:
                for x_tile in range(x_inicio, x_fin, tile.get_width()):
                    ancho_restante = min(tile.get_width(), x_fin - x_tile)
                    surf.blit(
                        tile,
                        (x_tile, y_suelo - alto_pared),
                        area=pygame.Rect(0, 0, ancho_restante, tile.get_height()),
                    )
        aberturas = [
            escalera["x"]
            for escalera in escenario.escaleras
            if escalera["piso_superior"] == piso
        ]
        if aberturas:
            for x_escalera in aberturas:
                pygame.draw.line(
                    surf,
                    color_suelo,
                    (x_inicio, y_suelo),
                    (x_escalera - 27, y_suelo),
                    4,
                )
                x_siguiente = x_escalera + 26
                if x_siguiente < x_fin:
                    pygame.draw.line(
                        surf,
                        color_suelo,
                        (x_siguiente, y_suelo),
                        (x_fin, y_suelo),
                        4,
                    )
        else:
            pygame.draw.line(
                surf, color_suelo, (x_inicio, y_suelo), (x_fin, y_suelo), 4
            )

    techo_edificio = min(escenario.pisos_y) - altura_piso
    base_edificio = max(escenario.pisos_y)
    pygame.draw.line(
        surf, color_tinta, (x_izq, techo_edificio), (x_der, techo_edificio), 8
    )
    pygame.draw.line(
        surf, color_tinta, (x_izq, techo_edificio), (x_izq, base_edificio), 8
    )
    pygame.draw.line(
        surf, color_tinta, (x_der, techo_edificio), (x_der, base_edificio), 8
    )

    for puerta_aula in escenario.puertas_aula:
        x_puerta = puerta_aula["x"]
        y_suelo = escenario.obtener_y_piso(puerta_aula["piso"])
        ancho_puerta = 48
        alto_puerta = 88
        y_puerta = y_suelo - alto_puerta
        nombre_puerta = (
            "puerta_r3.png" if escenario.id == "r3" else "puerta_aula.png"
        )
        sprite_puerta = assets_loader.load(nombre_puerta, (48, 88))
        if sprite_puerta is None:
            pygame.draw.rect(
                surf,
                tema.get("puerta_aula_marco", (255, 255, 255)),
                (x_puerta - ancho_puerta // 2, y_puerta, ancho_puerta, alto_puerta),
            )
            pygame.draw.rect(
                surf,
                color_tinta,
                (x_puerta - ancho_puerta // 2, y_puerta, ancho_puerta, alto_puerta),
                2,
            )
            pygame.draw.rect(
                surf,
                tema.get("puerta_aula", (175, 125, 85)),
                (x_puerta - 18, y_puerta + 9, 36, alto_puerta - 9),
            )
            pygame.draw.rect(
                surf,
                tema.get("picaporte", (240, 200, 50)),
                (x_puerta + 9, y_puerta + 51, 5, 5),
                border_radius=2,
            )
        else:
            rect_puerta = sprite_puerta.get_rect(midbottom=(x_puerta, y_suelo))
            surf.blit(sprite_puerta, rect_puerta)
        etiqueta = puerta_aula.get("etiqueta", "AULA")
        texto_etiqueta = f_etiqueta_puerta.render(etiqueta, True, color_tinta)
        placa = pygame.Rect(
            0,
            0,
            texto_etiqueta.get_width() + 8,
            texto_etiqueta.get_height() + 2,
        )
        placa.midbottom = (x_puerta, y_puerta - 2)
        pygame.draw.rect(surf, tema.get("papel", (255, 255, 255)), placa)
        pygame.draw.rect(surf, color_tinta, placa, 1)
        surf.blit(texto_etiqueta, texto_etiqueta.get_rect(center=placa.center))

    puerta = escenario.puerta_bloqueada
    if puerta is not None:
        x_puerta = puerta["x"]
        y_suelo = escenario.obtener_y_piso(puerta["piso"])
        y_techo = y_suelo - altura_piso
        y_reja = y_suelo - 85
        sprite_bloqueo = assets_loader.load(
            (
                "puerta_bloqueada_abierta.png"
                if puerta_abierta
                else "puerta_bloqueada_cerrada.png"
            ),
            (18, 85) if puerta_abierta else (28, 85),
        )
        ancho_marco = max(28, sprite_bloqueo.get_width() if sprite_bloqueo else 0)
        dintel = pygame.Rect(
            x_puerta - ancho_marco // 2,
            y_techo,
            ancho_marco,
            y_reja - y_techo,
        )
        pygame.draw.rect(surf, tema.get("puerta_pared", (95, 85, 80)), dintel)
        pygame.draw.rect(surf, color_tinta, dintel, 2)
        if not puerta_abierta:
            if sprite_bloqueo is None:
                pygame.draw.rect(
                    surf,
                    tema.get("puerta", (150, 100, 60)),
                    (x_puerta - 6, y_reja, 12, 85),
                )
                pygame.draw.rect(
                    surf, color_tinta, (x_puerta - 6, y_reja, 12, 85), 2
                )
                pygame.draw.rect(
                    surf,
                    tema.get("picaporte", (240, 200, 50)),
                    (x_puerta - 7, y_suelo - 48, 14, 14),
                    border_radius=2,
                )
                pygame.draw.rect(
                    surf,
                    color_tinta,
                    (x_puerta - 7, y_suelo - 48, 14, 14),
                    1,
                    border_radius=2,
                )
            else:
                surf.blit(
                    sprite_bloqueo,
                    sprite_bloqueo.get_rect(midbottom=(x_puerta, y_suelo)),
                )
            if (
                jugador.piso == puerta["piso"]
                and abs(jugador.x - x_puerta) < 55
                and jugador.timer_abriendo == 0
            ):
                surf.blit(
                    f_peq.render("[E] Forzar Puerta", True, COLOR_AMBAR),
                    (x_puerta - 52, y_suelo - 102),
                )
        else:
            if sprite_bloqueo is None:
                pygame.draw.rect(
                    surf,
                    tema.get("puerta_abierta", (180, 210, 180)),
                    (x_puerta - 4, y_reja, 8, 85),
                    1,
                )
            else:
                surf.blit(
                    sprite_bloqueo,
                    sprite_bloqueo.get_rect(midbottom=(x_puerta, y_suelo)),
                )

    es_r3 = escenario.id == "r3"
    color_larguero = (100, 116, 139) if es_r3 else (71, 85, 105)
    color_peldano = (226, 232, 240) if es_r3 else (180, 130, 85)
    color_sombra_peldano = (148, 163, 184) if es_r3 else (120, 74, 45)
    for escalera in escenario.escaleras:
        x_escalera = escalera["x"]
        y_inferior = escalera["y_inferior"]
        y_superior = escalera["y_superior"]
        alto_escalera = y_inferior - y_superior
        if alto_escalera <= 0:
            continue

        rieles = (
            (x_escalera - 25, y_inferior, x_escalera - 11, y_superior),
            (x_escalera + 11, y_inferior, x_escalera + 25, y_superior),
        )
        for x_inicio_riel, y_inicio_riel, x_fin_riel, y_fin_riel in rieles:
            pygame.draw.line(
                surf,
                color_tinta,
                (x_inicio_riel, y_inicio_riel),
                (x_fin_riel, y_fin_riel),
                9,
            )
            pygame.draw.line(
                surf,
                color_larguero,
                (x_inicio_riel, y_inicio_riel),
                (x_fin_riel, y_fin_riel),
                5,
            )

        for y_escalon in range(y_superior + 12, y_inferior, 18):
            progreso = (y_inferior - y_escalon) / alto_escalera
            centro_escalon = round(x_escalera - 7 + 14 * progreso)
            peldaño = pygame.Rect(centro_escalon - 17, y_escalon - 3, 34, 9)
            pygame.draw.rect(surf, color_tinta, peldaño)
            pygame.draw.rect(
                surf,
                color_sombra_peldano,
                (peldaño.x + 2, peldaño.y + 5, peldaño.width - 4, 3),
            )
            pygame.draw.rect(
                surf,
                color_peldano,
                (peldaño.x + 2, peldaño.y + 1, peldaño.width - 4, 4),
            )

    impresora = escenario.impresora
    if impresora is not None:
        y_suelo = escenario.obtener_y_piso(impresora["piso"])
        x_impresora = impresora["x"]
        etiqueta_impresora = escenario.etiqueta_destino
        nombre_modulo = (
            "biblioteca.png"
            if etiqueta_impresora == "BIBLIOTECA" or escenario.id == "r3"
            else "tienda.png"
        )
        sprite_modulo = assets_loader.load(nombre_modulo, (106, 90))
        if sprite_modulo is None:
            pygame.draw.rect(
                surf,
                tema.get("tienda", (255, 220, 120)),
                (x_impresora - 55, y_suelo - 80, 110, 80),
            )
            pygame.draw.rect(
                surf, color_tinta, (x_impresora - 55, y_suelo - 80, 110, 80), 2
            )
        else:
            surf.blit(
                sprite_modulo,
                sprite_modulo.get_rect(midbottom=(x_impresora, y_suelo)),
            )
        fuente_destino = f_peq
        if fuente_destino.size(etiqueta_impresora)[0] > 94:
            for tamano in range(12, 7, -1):
                fuente_destino = pygame.font.SysFont("consolas", tamano, bold=True)
                if fuente_destino.size(etiqueta_impresora)[0] <= 94:
                    break
        texto_impresora = fuente_destino.render(
            etiqueta_impresora, True, color_tinta
        )
        alto_modulo = sprite_modulo.get_height() if sprite_modulo else 80
        _blit_etiqueta_con_fondo(
            surf,
            texto_impresora,
            (x_impresora, y_suelo),
            color_tinta,
            color_fondo=(254, 240, 178, 255),
            grosor_borde=2,
            borde_inferior=y_suelo - alto_modulo - 2,
        )

    caja_luz = escenario.caja_luz
    if caja_luz is not None:
        x_luz = caja_luz["x"]
        y_suelo = escenario.obtener_y_piso(caja_luz["piso"])
        y_luz = y_suelo - 58
        sprite_luz = assets_loader.load("caja_luz.png", (34, 42))
        color_caja = (
            tema.get("caja_luz", (240, 210, 70))
            if cd_luz == 0
            else (160, 160, 160)
        )
        if sprite_luz is None:
            pygame.draw.rect(
                surf, color_caja, (x_luz - 16, y_luz, 32, 40), border_radius=4
            )
            pygame.draw.rect(
                surf, color_tinta, (x_luz - 16, y_luz, 32, 40), 2, border_radius=4
            )
        else:
            surf.blit(
                sprite_luz,
                sprite_luz.get_rect(center=(x_luz, y_suelo - 38)),
            )
        indicador_luz = (
            tema.get("caja_luz", (240, 210, 70))
            if cd_luz == 0
            else (120, 120, 130)
        )
        pygame.draw.circle(surf, indicador_luz, (x_luz, y_luz + 7), 3)
        surf.blit(f_peq.render("⚡", True, color_tinta), (x_luz - 5, y_luz + 11))
        if (
            jugador.piso == caja_luz["piso"]
            and abs(jugador.x - x_luz) < 55
            and cd_luz == 0
        ):
            surf.blit(
                f_peq.render("[E] Apagón", True, COLOR_AMBAR),
                (x_luz - 35, y_luz - 20),
            )
        elif cd_luz > 0:
            surf.blit(
                f_peq.render(f"{cd_luz // FPS + 1}s", True, color_tinta),
                (x_luz - 10, y_luz - 18),
            )

    hoja = escenario.hoja_curso
    if hoja is not None:
        x_hoja = hoja["x"]
        y_suelo = escenario.obtener_y_piso(hoja["piso"])
        y_hoja = y_suelo - 65
        if not hoja_usada:
            s_lampara = pygame.Surface((70, 65), pygame.SRCALPHA)
            pygame.draw.polygon(
                s_lampara,
                (255, 240, 150, 75),
                [(25, 0), (45, 0), (70, 65), (0, 65)],
            )
            surf.blit(s_lampara, (x_hoja - 35, y_hoja - 30))
            sprite_hoja = assets_loader.load("hoja_curso.png", (42, 65))
            if sprite_hoja is None:
                pygame.draw.rect(
                    surf,
                    tema.get("papel", (255, 255, 255)),
                    (x_hoja - 12, y_hoja, 24, 30),
                    border_radius=2,
                )
                pygame.draw.rect(
                    surf, COLOR_RUMOR, (x_hoja - 12, y_hoja, 24, 30), 2,
                    border_radius=2,
                )
                pygame.draw.line(
                    surf, color_tinta,
                    (x_hoja - 7, y_hoja + 8), (x_hoja + 7, y_hoja + 8), 2,
                )
                pygame.draw.line(
                    surf, color_tinta,
                    (x_hoja - 7, y_hoja + 15), (x_hoja + 7, y_hoja + 15), 2,
                )
            else:
                surf.blit(
                    sprite_hoja,
                    sprite_hoja.get_rect(midbottom=(x_hoja, y_suelo)),
                )
            if jugador.piso == hoja["piso"] and abs(jugador.x - x_hoja) < 55:
                surf.blit(
                    f_peq.render("[E] Alterar Hoja", True, COLOR_RUMOR),
                    (x_hoja - 50, y_hoja - 22),
                )
        else:
            surf.blit(
                f_peq.render("¡Alterada!", True, COLOR_VERDE),
                (x_hoja - 30, y_hoja + 8),
            )

    if apagon_timer > 0:
        s_osc = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        s_osc.fill((20, 25, 45, 75))
        surf.blit(s_osc, (0, 55))

    for camara in contexto["camaras"]:
        activa = camara.activa and apagon_timer <= 0
        y_techo = (
            camara.escenario.obtener_y_piso(camara.piso)
            - camara.escenario.altura_piso
        )
        y_suelo = camara.escenario.obtener_y_piso(camara.piso)
        sprite_camara = assets_loader.load("camara.png", (26, 18))
        rect_camara = (
            sprite_camara.get_rect(midtop=(camara.x, y_techo))
            if sprite_camara is not None
            else None
        )
        if activa:
            s_cam = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
            vertice_cono = (
                rect_camara.midbottom
                if rect_camara is not None
                else (camara.x, camara.y + 8)
            )
            pygame.draw.polygon(
                s_cam,
                COLOR_CAMARA_ON,
                [
                    vertice_cono,
                    (camara.min_x, y_suelo),
                    (camara.max_x, y_suelo),
                ],
            )
            surf.blit(s_cam, (0, 0))
        if sprite_camara is None:
            color_led = COLOR_ROJO if activa else (120, 120, 130)
            pygame.draw.rect(
                surf, (50, 55, 65), (camara.x - 10, camara.y, 20, 12),
                border_radius=3,
            )
            pygame.draw.circle(surf, color_led, (camara.x, camara.y + 6), 4)
        else:
            surf.blit(
                sprite_camara,
                rect_camara,
            )
            if not activa:
                pygame.draw.circle(
                    surf, (120, 120, 130), rect_camara.midbottom, 3
                )


def dibujar_hud(surf, jugador, tiempo, esperando_trio_count, apagon_timer, nivel_actual, total_niveles, meta_dinero):
    pygame.draw.rect(surf, (22, 25, 34), (0, 0, ANCHO, 55))
    pygame.draw.line(surf, (55, 62, 78), (0, 55), (ANCHO, 55), 1)

    # Esquina izquierda: Nivel
    surf.blit(
        f_ui.render(f"Nivel {nivel_actual}/{total_niveles}", True, (241, 245, 249)),
        (20, 17),
    )

    # Lado izquierdo (subcentrado): Rumor
    t_rumor = f_ui.render(
        f"Rumor: {esperando_trio_count}/3", True, (251, 146, 60)
    )
    surf.blit(t_rumor, t_rumor.get_rect(center=(ANCHO // 4 + 15, 27)))

    # Centro: Contador de tiempo
    color_tiempo = (248, 113, 113) if tiempo <= 10 else (241, 245, 249)
    t_tiempo = f_sub.render(f"{int(tiempo)}s", True, color_tiempo)
    surf.blit(t_tiempo, t_tiempo.get_rect(center=(ANCHO // 2, 27)))

    if apagon_timer > 0:
        t_ap = f_peq.render(f"APAGÓN {apagon_timer // FPS + 1}s", True, COLOR_AMBAR)
        surf.blit(t_ap, t_ap.get_rect(center=(ANCHO // 2 + 78, 27)))

    # Lado derecho (subcentrado): Puntos
    t_pts = f_ui.render(
        f"{jugador.dinero} / {meta_dinero} Pts", True, (74, 222, 128)
    )
    surf.blit(t_pts, t_pts.get_rect(center=(ANCHO * 3 // 4 - 10, 27)))

    # Esquina derecha: Símbolos de alarma
    for i in range(MAX_FALTAS):
        fx, fy = ANCHO - 92 + i * 30, 27
        color_foco = (239, 68, 68) if i < jugador.faltas else (51, 65, 85)
        pygame.draw.circle(surf, color_foco, (fx, fy), 10)
        pygame.draw.circle(surf, (203, 213, 225), (fx, fy), 10, 2)


def _cargar_gif(nombre_archivo, max_ancho=888, max_alto=568):
    clave = (nombre_archivo, max_ancho, max_alto)
    if clave in _GIF_CACHE:
        return _GIF_CACHE[clave]

    ruta = os.path.join(ASSETS_DIR, nombre_archivo)
    if not os.path.exists(ruta):
        _GIF_CACHE[clave] = None
        return None

    imagen = Image.open(ruta)
    frames = []
    duracion_total = 0
    tiene_display = pygame.display.get_surface() is not None
    velo = pygame.Surface((max_ancho, max_alto), pygame.SRCALPHA)
    velo.fill((12, 16, 26, 125))

    for frame in ImageSequence.Iterator(imagen):
        duracion = max(30, int(frame.info.get("duration", 80) or 80))
        rgb = frame.convert("RGB")
        orig_w, orig_h = rgb.size

        lienzo = pygame.Surface((max_ancho, max_alto))

        escala_fondo = max(max_ancho / orig_w, max_alto / orig_h)
        bg_w = max(1, int(round(orig_w * escala_fondo)))
        bg_h = max(1, int(round(orig_h * escala_fondo)))
        bg_rgb = rgb.resize((bg_w, bg_h), Image.Resampling.BILINEAR)
        crop_x = (bg_w - max_ancho) // 2
        crop_y = (bg_h - max_alto) // 2
        bg_rgb = bg_rgb.crop((crop_x, crop_y, crop_x + max_ancho, crop_y + max_alto))
        bg_surf = pygame.image.frombuffer(bg_rgb.tobytes(), bg_rgb.size, "RGB")
        lienzo.blit(bg_surf, (0, 0))
        lienzo.blit(velo, (0, 0))

        escala_fg = min(max_ancho / orig_w, max_alto / orig_h)
        fg_w = max(1, int(round(orig_w * escala_fg)))
        fg_h = max(1, int(round(orig_h * escala_fg)))
        fg_rgb = rgb.resize((fg_w, fg_h), Image.Resampling.BILINEAR)
        fg_surf = pygame.image.frombuffer(fg_rgb.tobytes(), fg_rgb.size, "RGB")
        lienzo.blit(fg_surf, ((max_ancho - fg_w) // 2, (max_alto - fg_h) // 2))

        if tiene_display:
            lienzo = lienzo.convert()
        frames.append((lienzo, duracion))
        duracion_total += duracion

    datos = (frames, max(1, duracion_total)) if frames else None
    _GIF_CACHE[clave] = datos
    return datos


def _obtener_frame_gif(nombre_archivo, max_ancho=888, max_alto=568):
    datos = _cargar_gif(nombre_archivo, max_ancho, max_alto)
    if not datos:
        return None
    frames, duracion_total = datos
    pos_audio = -1
    if pygame.mixer.get_init() and pygame.mixer.music.get_busy():
        pos_audio = pygame.mixer.music.get_pos()
    transcurrido = pos_audio if pos_audio >= 0 else max(0, pygame.time.get_ticks() - _inicio_gif_ms)
    t_actual = transcurrido % duracion_total
    acumulado = 0
    for surf, duracion in frames:
        acumulado += duracion
        if t_actual < acumulado:
            return surf
    return frames[-1][0]


def pantalla_mensaje(titulo, subtitulo, color, lineas, gif_nombre=None):
    pantalla.fill(COLOR_PAPEL)
    marco_ext = pygame.Rect(30, 30, ANCHO - 60, ALTO - 60)
    t1 = f_titulo.render(titulo, True, color)
    t2 = f_sub.render(subtitulo, True, COLOR_TINTA)

    frame_gif = _obtener_frame_gif(gif_nombre, marco_ext.width - 12, marco_ext.height - 12) if gif_nombre else None
    if frame_gif is not None:
        area_gif = pygame.Rect(marco_ext.x + 6, marco_ext.y + 6, frame_gif.get_width(), frame_gif.get_height())
        pantalla.blit(frame_gif, area_gif.topleft)
        pygame.draw.rect(pantalla, COLOR_TINTA, marco_ext, 4)

        # Banda superior semitransparente para título y subtítulo
        banda_sup = pygame.Surface((ANCHO - 120, 88), pygame.SRCALPHA)
        pygame.draw.rect(banda_sup, (248, 246, 238, 225), banda_sup.get_rect(), border_radius=12)
        pygame.draw.rect(banda_sup, color, banda_sup.get_rect(), 3, border_radius=12)
        pantalla.blit(banda_sup, (60, 44))
        pantalla.blit(t1, (ANCHO // 2 - t1.get_width() // 2, 50))
        pantalla.blit(t2, (ANCHO // 2 - t2.get_width() // 2, 96))

        # Banda inferior semitransparente para resumen y controles
        lineas_visibles = [linea for linea in lineas if linea]
        alto_inf = max(56, len(lineas_visibles) * 26 + 22)
        y_inf = ALTO - 44 - alto_inf
        banda_inf = pygame.Surface((ANCHO - 120, alto_inf), pygame.SRCALPHA)
        pygame.draw.rect(banda_inf, (248, 246, 238, 225), banda_inf.get_rect(), border_radius=12)
        pygame.draw.rect(banda_inf, COLOR_TINTA, banda_inf.get_rect(), 3, border_radius=12)
        pantalla.blit(banda_inf, (60, y_inf))

        y = y_inf + 14
        for linea in lineas_visibles:
            t = f_ui.render(linea, True, COLOR_TINTA)
            pantalla.blit(t, (ANCHO // 2 - t.get_width() // 2, y))
            y += 26
    else:
        pygame.draw.rect(pantalla, COLOR_TINTA, marco_ext, 3)
        pantalla.blit(t1, (ANCHO // 2 - t1.get_width() // 2, 75))
        pantalla.blit(t2, (ANCHO // 2 - t2.get_width() // 2, 130))
        y = 190
        for linea in lineas:
            t = f_ui.render(linea, True, COLOR_TINTA)
            pantalla.blit(t, (ANCHO // 2 - t.get_width() // 2, y))
            y += 30
    pygame.display.flip()
