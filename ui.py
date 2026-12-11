import pygame

from assets_loader import assets_loader
from config import (
    ALTO, ANCHO, COLOR_AMBAR, COLOR_CAMARA_ON, COLOR_PAPEL, COLOR_ROJO,
    COLOR_RUMOR, COLOR_TINTA, COLOR_VERDE, FPS, MAX_FALTAS,
)

pantalla = None
reloj = None
f_titulo = None
f_sub = None
f_ui = None
f_peq = None
f_piso = None
f_etiqueta_puerta = None


def inicializar_ui():
    global pantalla, reloj, f_titulo, f_sub, f_ui, f_peq
    global f_piso, f_etiqueta_puerta
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("¿Era Impreso?! — 3 Pisos (Sigilo)")
    reloj = pygame.time.Clock()
    f_titulo = pygame.font.SysFont("georgia", 36, bold=True)
    f_sub = pygame.font.SysFont("arial", 20, bold=True)
    f_ui = pygame.font.SysFont("arial", 17, bold=True)
    f_peq = pygame.font.SysFont("arial", 13, bold=True)
    f_piso = pygame.font.SysFont("arial", 11, bold=True)
    f_etiqueta_puerta = pygame.font.SysFont("arial", 10, bold=True)
    return pantalla, reloj


def _blit_etiqueta_con_fondo(surf, texto, centro, color_tinta):
    placa = texto.get_rect(center=centro).inflate(8, 4)
    fondo = pygame.Surface(placa.size, pygame.SRCALPHA)
    fondo.fill((248, 246, 238, 210))
    surf.blit(fondo, placa)
    pygame.draw.rect(surf, (*color_tinta, 150), placa, 1)
    surf.blit(texto, texto.get_rect(center=placa.center))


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
        pygame.draw.line(
            surf, color_suelo, (x_inicio, y_suelo), (x_fin, y_suelo), 4
        )
        nombre = (
            escenario.nombres_pisos[piso]
            if piso < len(escenario.nombres_pisos)
            else f"PISO {piso + 1}"
        )
        texto_piso = f_piso.render(
            nombre, True, tema.get("texto", (110, 110, 120))
        )
        _blit_etiqueta_con_fondo(
            surf,
            texto_piso,
            (x_izq + texto_piso.get_width() // 2 + 8, y_suelo - altura_piso + 23),
            color_tinta,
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
        if fuente_destino.size(etiqueta_impresora)[0] > 100:
            for tamano in range(12, 7, -1):
                fuente_destino = pygame.font.SysFont("arial", tamano, bold=True)
                if fuente_destino.size(etiqueta_impresora)[0] <= 100:
                    break
        texto_impresora = fuente_destino.render(
            etiqueta_impresora, True, color_tinta
        )
        y_etiqueta = y_suelo - (82 if sprite_modulo is not None else 48)
        _blit_etiqueta_con_fondo(
            surf,
            texto_impresora,
            (x_impresora, y_etiqueta),
            color_tinta,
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

    color_escalera = tema.get("escalera", (165, 130, 95))
    for escalera in escenario.escaleras:
        x_escalera = escalera["x"]
        y_inferior = escalera["y_inferior"]
        y_superior = escalera["y_superior"]
        pygame.draw.rect(
            surf,
            color_escalera,
            (x_escalera - 22, y_superior, 44, y_inferior - y_superior),
            3,
        )
        for y_escalon in range(y_superior + 15, y_inferior, 18):
            pygame.draw.line(
                surf,
                color_escalera,
                (x_escalera - 22, y_escalon),
                (x_escalera + 22, y_escalon),
                3,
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
    pygame.draw.rect(surf, (235, 230, 215), (0, 0, ANCHO, 55))
    pygame.draw.line(surf, COLOR_TINTA, (0, 55), (ANCHO, 55), 3)
    surf.blit(f_ui.render(f"Puntos: {jugador.dinero} / {meta_dinero} Pts", True, COLOR_VERDE), (15, 17))
    surf.blit(f_ui.render(f"Nivel {nivel_actual}/{total_niveles}", True, COLOR_TINTA), (175, 17))
    surf.blit(f_ui.render(f"Rumor: {esperando_trio_count}/3", True, COLOR_RUMOR), (265, 17))
    surf.blit(f_peq.render("Alarmas:", True, COLOR_TINTA), (365, 20))
    for i in range(MAX_FALTAS):
        fx, fy = 435 + i * 28, 27
        color_foco = COLOR_ROJO if i < jugador.faltas else (175, 170, 165)
        pygame.draw.circle(surf, color_foco, (fx, fy), 10)
        pygame.draw.circle(surf, COLOR_TINTA, (fx, fy), 10, 2)
    if apagon_timer > 0:
        surf.blit(f_ui.render(f"APAGÓN: {apagon_timer // FPS + 1}s", True, COLOR_AMBAR), (525, 17))
    else:
        surf.blit(f_peq.render("A/D mover | W/S escaleras | ESPACIO rumor | E usar", True, COLOR_TINTA), (525, 20))
    surf.blit(f_sub.render(f"{int(tiempo)}s", True, COLOR_TINTA), (ANCHO - 60, 15))


def pantalla_mensaje(titulo, subtitulo, color, lineas):
    pantalla.fill(COLOR_PAPEL)
    pygame.draw.rect(pantalla, COLOR_TINTA, (30, 30, ANCHO - 60, ALTO - 60), 3)
    t1 = f_titulo.render(titulo, True, color)
    t2 = f_sub.render(subtitulo, True, COLOR_TINTA)
    pantalla.blit(t1, (ANCHO // 2 - t1.get_width() // 2, 75))
    pantalla.blit(t2, (ANCHO // 2 - t2.get_width() // 2, 130))
    y = 190
    for linea in lineas:
        t = f_ui.render(linea, True, COLOR_TINTA)
        pantalla.blit(t, (ANCHO // 2 - t.get_width() // 2, y))
        y += 30
    pygame.display.flip()
