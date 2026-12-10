import pygame

from config import (
    ALTO, ANCHO, COLOR_AMBAR, COLOR_PAPEL, COLOR_ROJO, COLOR_RUMOR,
    COLOR_TINTA, COLOR_VERDE, FPS, MAX_FALTAS,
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

    for piso, y_suelo in enumerate(escenario.pisos_y):
        min_x, max_x = escenario.limites_piso[piso]
        x_inicio, x_fin = min_x - 15, max_x + 15
        pygame.draw.rect(
            surf,
            color_pared,
            (
                x_inicio,
                y_suelo - altura_piso + 15,
                x_fin - x_inicio,
                altura_piso - 15,
            ),
        )
        pygame.draw.line(
            surf, color_suelo, (x_inicio, y_suelo), (x_fin, y_suelo), 4
        )
        nombre = (
            escenario.nombres_pisos[piso]
            if piso < len(escenario.nombres_pisos)
            else f"PISO {piso + 1}"
        )
        surf.blit(
            f_piso.render(nombre, True, tema.get("texto", (110, 110, 120))),
            (min_x + 4, y_suelo - altura_piso + 17),
        )

    for puerta_aula in escenario.puertas_aula:
        x_puerta = puerta_aula["x"]
        y_suelo = escenario.obtener_y_piso(puerta_aula["piso"])
        ancho_puerta = 48
        alto_puerta = 88
        y_puerta = y_suelo - alto_puerta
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
        y_techo = y_suelo - altura_piso + 15
        pygame.draw.rect(
            surf,
            tema.get("puerta_pared", (95, 85, 80)),
            (x_puerta - 8, y_techo, 16, altura_piso - 95),
        )
        pygame.draw.rect(
            surf, color_tinta, (x_puerta - 8, y_techo, 16, altura_piso - 95), 2
        )
        if not puerta_abierta:
            pygame.draw.rect(
                surf,
                tema.get("puerta", (150, 100, 60)),
                (x_puerta - 6, y_suelo - 80, 12, 80),
            )
            pygame.draw.rect(
                surf, color_tinta, (x_puerta - 6, y_suelo - 80, 12, 80), 2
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
            pygame.draw.rect(
                surf,
                tema.get("puerta_abierta", (180, 210, 180)),
                (x_puerta - 4, y_suelo - 80, 8, 80),
                1,
            )

    impresora = escenario.impresora
    if impresora is not None:
        y_suelo = escenario.obtener_y_piso(impresora["piso"])
        x_impresora = impresora["x"]
        pygame.draw.rect(
            surf,
            tema.get("tienda", (255, 220, 120)),
            (x_impresora - 55, y_suelo - 80, 110, 80),
        )
        pygame.draw.rect(
            surf, color_tinta, (x_impresora - 55, y_suelo - 80, 110, 80), 2
        )
        etiqueta_impresora = escenario.etiqueta_destino
        fuente_destino = f_peq
        if fuente_destino.size(etiqueta_impresora)[0] > 100:
            for tamano in range(12, 7, -1):
                fuente_destino = pygame.font.SysFont("arial", tamano, bold=True)
                if fuente_destino.size(etiqueta_impresora)[0] <= 100:
                    break
        texto_impresora = fuente_destino.render(
            etiqueta_impresora, True, color_tinta
        )
        surf.blit(
            texto_impresora,
            (x_impresora - texto_impresora.get_width() // 2, y_suelo - 48),
        )

    caja_luz = escenario.caja_luz
    if caja_luz is not None:
        x_luz = caja_luz["x"]
        y_luz = escenario.obtener_y_piso(caja_luz["piso"]) - 58
        color_caja = (
            tema.get("caja_luz", (240, 210, 70))
            if cd_luz == 0
            else (160, 160, 160)
        )
        pygame.draw.rect(
            surf, color_caja, (x_luz - 16, y_luz, 32, 40), border_radius=4
        )
        pygame.draw.rect(
            surf, color_tinta, (x_luz - 16, y_luz, 32, 40), 2, border_radius=4
        )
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
        y_hoja = escenario.obtener_y_piso(hoja["piso"]) - 65
        if not hoja_usada:
            s_lampara = pygame.Surface((70, 65), pygame.SRCALPHA)
            pygame.draw.polygon(
                s_lampara,
                (255, 240, 150, 75),
                [(25, 0), (45, 0), (70, 65), (0, 65)],
            )
            surf.blit(s_lampara, (x_hoja - 35, y_hoja - 30))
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
        camara.dibujar(surf, apagon_timer > 0)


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
