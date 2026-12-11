import math
import pygame

from config import ALTO, ANCHO, COLOR_AMBAR, COLOR_JUGADOR, COLOR_ROJO, COLOR_TINTA, COLOR_VERDE


OX = 520
OY = -50

COLOR_CESPED = (98, 168, 72)
COLOR_CESPED_CLARO = (118, 186, 86)
COLOR_CALLE = (150, 158, 168)
COLOR_ACERA = (205, 208, 212)
COLOR_ACERA_BORDE = (135, 140, 148)
COLOR_BLANCO = (255, 255, 255)
COLOR_ORO = (255, 212, 55)
COLOR_ESTRELLA_VACIA = (95, 75, 55)
COLOR_TITULO_AZUL = (38, 158, 235)
COLOR_BOTON_VERDE = (34, 139, 34)
COLOR_BOTON_VERDE_HOVER = (46, 160, 50)

# Colores arquitectónicos de la Facultad de Ciencias
COL_CONCRETO_TOP = (232, 230, 224)
COL_CONCRETO_IZQ = (212, 210, 203)
COL_CONCRETO_DER = (182, 180, 174)
COL_BLANCO_TOP = (248, 248, 244)
COL_BLANCO_IZQ = (238, 238, 232)
COL_BLANCO_DER = (212, 212, 206)
COL_LADRILLO_IZQ = (182, 74, 52)
COL_LADRILLO_DER = (148, 56, 38)
COL_GUINDA_IZQ = (136, 34, 28)
COL_GUINDA_DER = (105, 24, 20)
COL_VIDRIO_IZQ = (36, 52, 60)
COL_VIDRIO_DER = (26, 38, 46)

CENTROS_NIVELES = {
    1: (445, 505),
    2: (145, 378),
    3: (335, 222),
    4: (535, 165),
    5: (760, 215),
}

HITBOX_PABELLONES = {
    1: pygame.Rect(375, 435, 145, 115),
    2: pygame.Rect(55, 315, 195, 125),
    3: pygame.Rect(225, 160, 225, 115),
    4: pygame.Rect(425, 55, 200, 140),
    5: pygame.Rect(645, 135, 275, 175),
}

DESCRIPCIONES_NIVELES = {
    1: "Convence a 3 estudiantes sin que te vea el profe.",
    2: "R3 y Biblioteca: esquiva las cámaras y al Profe Historia.",
    3: "Pabellón Central: cuidado con la Práctica Sin IA.",
    4: "Pabellón de Aulas: ¡el Profe Pokémon te perseguirá!",
    5: "Caos en la Facultad: 4 pisos y todos los profes.",
}

_FONDO_CACHE = None
_FUENTES = {}


def _fuente(nombre, tamano, negrita=True):
    clave = (nombre, tamano, negrita)
    if clave not in _FUENTES:
        _FUENTES[clave] = pygame.font.SysFont(nombre, tamano, bold=negrita)
    return _FUENTES[clave]


def iso(u, v, z=0):
    return (
        int(round(OX + (u - v))),
        int(round(OY + 0.5 * (u + v) - z)),
    )


def _poligono(surf, puntos, color, borde=COLOR_TINTA, grosor=2):
    pygame.draw.polygon(surf, color, puntos)
    if borde is not None and grosor > 0:
        pygame.draw.polygon(surf, borde, puntos, grosor)


def _prisma(surf, u0, v0, du, dv, z0, dz, col_top, col_izq, col_der, borde=COLOR_TINTA):
    p_izq = [
        iso(u0, v0 + dv, z0),
        iso(u0 + du, v0 + dv, z0),
        iso(u0 + du, v0 + dv, z0 + dz),
        iso(u0, v0 + dv, z0 + dz),
    ]
    p_der = [
        iso(u0 + du, v0 + dv, z0),
        iso(u0 + du, v0, z0),
        iso(u0 + du, v0, z0 + dz),
        iso(u0 + du, v0 + dv, z0 + dz),
    ]
    p_top = [
        iso(u0, v0, z0 + dz),
        iso(u0 + du, v0, z0 + dz),
        iso(u0 + du, v0 + dv, z0 + dz),
        iso(u0, v0 + dv, z0 + dz),
    ]
    _poligono(surf, p_izq, col_izq, borde, 2)
    _poligono(surf, p_der, col_der, borde, 2)
    _poligono(surf, p_top, col_top, borde, 2)


def _muro_vidrio_izq(surf, u0, v_fija, du, z0, dz, cols=5, filas=3):
    pts = [
        iso(u0, v_fija, z0),
        iso(u0 + du, v_fija, z0),
        iso(u0 + du, v_fija, z0 + dz),
        iso(u0, v_fija, z0 + dz),
    ]
    _poligono(surf, pts, COL_VIDRIO_IZQ, COLOR_TINTA, 2)
    for c in range(1, cols):
        uc = u0 + du * c / cols
        pygame.draw.line(surf, (18, 26, 32), iso(uc, v_fija, z0), iso(uc, v_fija, z0 + dz), 1)
    for f in range(1, filas):
        zf = z0 + dz * f / filas
        pygame.draw.line(surf, (18, 26, 32), iso(u0, v_fija, zf), iso(u0 + du, v_fija, zf), 1)
    # Reflejo diagonal sutil en el cristal
    pygame.draw.line(
        surf,
        (78, 108, 124),
        iso(u0 + du * 0.12, v_fija, z0 + dz * 0.18),
        iso(u0 + du * 0.38, v_fija, z0 + dz * 0.85),
        2,
    )


def _muro_vidrio_der(surf, u_fija, v0, dv, z0, dz, cols=5, filas=3):
    pts = [
        iso(u_fija, v0, z0),
        iso(u_fija, v0 + dv, z0),
        iso(u_fija, v0 + dv, z0 + dz),
        iso(u_fija, v0, z0 + dz),
    ]
    _poligono(surf, pts, COL_VIDRIO_DER, COLOR_TINTA, 2)
    for c in range(1, cols):
        vc = v0 + dv * c / cols
        pygame.draw.line(surf, (15, 22, 28), iso(u_fija, vc, z0), iso(u_fija, vc, z0 + dz), 1)
    for f in range(1, filas):
        zf = z0 + dz * f / filas
        pygame.draw.line(surf, (15, 22, 28), iso(u_fija, v0, zf), iso(u_fija, v0 + dv, zf), 1)


def _dibujar_arbol(surf, u, v, escala=1.0):
    cx, cy = iso(u, v, 0)
    sombra = pygame.Rect(cx - int(14 * escala), cy - int(6 * escala), int(28 * escala), int(12 * escala))
    pygame.draw.ellipse(surf, (68, 128, 48), sombra)
    tronco_w = max(4, int(7 * escala))
    tronco_h = int(16 * escala)
    pygame.draw.rect(surf, (115, 72, 42), (cx - tronco_w // 2, cy - tronco_h, tronco_w, tronco_h))
    pygame.draw.rect(surf, COLOR_TINTA, (cx - tronco_w // 2, cy - tronco_h, tronco_w, tronco_h), 1)
    capas = [
        (0, -24, 15, (58, 132, 44)),
        (-6, -30, 12, (76, 156, 52)),
        (6, -29, 11, (68, 146, 48)),
        (0, -37, 11, (98, 178, 66)),
    ]
    for dx, dy, r, col in capas:
        px = cx + int(dx * escala)
        py = cy + int(dy * escala)
        rad = max(4, int(r * escala))
        pygame.draw.circle(surf, col, (px, py), rad)
        pygame.draw.circle(surf, COLOR_TINTA, (px, py), rad, 1)


def _dibujar_arbusto(surf, u, v, flores=True, color_flor=(245, 75, 65)):
    cx, cy = iso(u, v, 0)
    for dx, dy, r, col in [
        (-7, -4, 7, (54, 136, 46)),
        (6, -4, 7, (62, 148, 52)),
        (0, -8, 8, (78, 168, 60)),
    ]:
        pygame.draw.circle(surf, col, (cx + dx, cy + dy), r)
        pygame.draw.circle(surf, COLOR_TINTA, (cx + dx, cy + dy), r, 1)
    if flores:
        for fx, fy, fcol in [(-5, -7, color_flor), (3, -9, (255, 215, 60)), (6, -4, color_flor)]:
            pygame.draw.circle(surf, fcol, (cx + fx, cy + fy), 2)


def _dibujar_calzada_y_bloques(surf):
    surf.fill(COLOR_CESPED)

    for idx in range(-4, 14):
        u_a = idx * 85
        pts = [iso(u_a, -300), iso(u_a + 42, -300), iso(u_a + 42, 1100), iso(u_a, 1100)]
        pygame.draw.polygon(surf, COLOR_CESPED_CLARO, pts)

    bloques = [
        (-250, 100, 560, 175),
        (45, 360, 265, 340),
        (45, -160, 265, 445),
        (385, -160, 315, 445),
        (385, 360, 315, 340),
        (-250, 360, 210, 340),
        (780, -160, 280, 860),
    ]
    for u0, v0, du, dv in bloques:
        _prisma(surf, u0, v0, du, dv, 0, 5, COLOR_ACERA, COLOR_ACERA_BORDE, (118, 124, 132), borde=COLOR_TINTA)
        m = 10
        if du > 2 * m and dv > 2 * m:
            _poligono(
                surf,
                [
                    iso(u0 + m, v0 + m, 5),
                    iso(u0 + du - m, v0 + m, 5),
                    iso(u0 + du - m, v0 + dv - m, 5),
                    iso(u0 + m, v0 + dv - m, 5),
                ],
                COLOR_CESPED,
                borde=(82, 140, 58),
                grosor=1,
            )

    calles_u = [(-35, 80), (310, 75), (700, 80)]
    for u0, du in calles_u:
        _poligono(
            surf,
            [iso(u0, -260), iso(u0 + du, -260), iso(u0 + du, 1020), iso(u0, 1020)],
            COLOR_CALLE,
            borde=None,
            grosor=0,
        )
        u_c = u0 + du / 2
        for v in range(-220, 980, 42):
            pygame.draw.line(surf, (238, 240, 244), iso(u_c, v), iso(u_c, v + 22), 2)

    calles_v = [(285, 75), (700, 75)]
    for v0, dv in calles_v:
        _poligono(
            surf,
            [iso(-260, v0), iso(1060, v0), iso(1060, v0 + dv), iso(-260, v0 + dv)],
            COLOR_CALLE,
            borde=None,
            grosor=0,
        )
        v_c = v0 + dv / 2
        for u in range(-220, 1020, 42):
            if any(cu <= u <= cu + cdu for cu, cdu in calles_u):
                continue
            pygame.draw.line(surf, (238, 240, 244), iso(u, v_c), iso(u + 22, v_c), 2)

    for i in range(5):
        u_franja = 315 + i * 14
        _poligono(surf, [iso(u_franja, 288), iso(u_franja + 8, 288), iso(u_franja + 8, 304), iso(u_franja, 304)], COLOR_BLANCO, None, 0)
        _poligono(surf, [iso(u_franja, 341), iso(u_franja + 8, 341), iso(u_franja + 8, 357), iso(u_franja, 357)], COLOR_BLANCO, None, 0)
        v_franja = 290 + i * 14
        _poligono(surf, [iso(313, v_franja), iso(329, v_franja), iso(329, v_franja + 8), iso(313, v_franja + 8)], COLOR_BLANCO, None, 0)
        _poligono(surf, [iso(366, v_franja), iso(382, v_franja), iso(382, v_franja + 8), iso(366, v_franja + 8)], COLOR_BLANCO, None, 0)


def _dibujar_edificio_1(surf):
    # Nivel 1: Entrada & Tienda de Impresiones (pabellón de ladrillo + marquesina blanca + quiosco azul/blanco)
    # Jardinería de fondo a la izquierda
    _dibujar_arbol(surf, 418, 515, 0.92)
    # Sendero central de concreto hasta la calle
    _poligono(
        surf,
        [iso(498, 575, 6), iso(532, 575, 6), iso(532, 685, 6), iso(498, 685, 6)],
        (215, 212, 204),
        (135, 135, 130),
        1,
    )
    # Módulo introductorio de concreto y ladrillo rojo (estilo entrada de facultad)
    _prisma(surf, 452, 490, 96, 84, 6, 36, COL_CONCRETO_TOP, COL_LADRILLO_IZQ, COL_LADRILLO_DER)
    # Ventanal horizontal
    _muro_vidrio_izq(surf, 464, 574, 46, 20, 14, cols=3, filas=1)
    # Marquesina blanca de entrada
    _prisma(surf, 515, 558, 36, 32, 28, 7, COL_BLANCO_TOP, COL_BLANCO_IZQ, COL_BLANCO_DER)
    _poligono(surf, [iso(520, 574, 6), iso(540, 574, 6), iso(540, 574, 28), iso(520, 574, 28)], (45, 48, 56))
    # Quiosco azul y blanco de impresiones (inspirado en el quiosco de la foto 3)
    _prisma(surf, 564, 540, 26, 26, 6, 24, (238, 242, 248), (62, 128, 195), (48, 102, 162))
    _prisma(surf, 561, 537, 32, 32, 30, 5, (248, 250, 255), (218, 224, 232), (195, 202, 212))
    for u_a in (446, 468, 552, 575):
        _dibujar_arbusto(surf, u_a, 608, flores=True)


def _dibujar_edificio_2(surf):
    # Nivel 2: Centro de Investigación de la Facultad de Ciencias (R3 — foto centro_r3.jpg)
    # Explanada frontal pavimentada
    _poligono(
        surf,
        [iso(122, 628, 6), iso(295, 628, 6), iso(295, 686, 6), iso(122, 686, 6)],
        (216, 212, 205),
        (140, 138, 134),
        1,
    )

    # Volumen alto izquierdo blanco (desplazado hacia abajo-izquierda para no tapar Biblioteca FC)
    _prisma(surf, 126, 548, 64, 66, 6, 54, COL_BLANCO_TOP, COL_BLANCO_IZQ, COL_BLANCO_DER)
    for z_l in (20, 34, 48):
        pygame.draw.line(surf, (192, 192, 186), iso(126, 614, z_l), iso(190, 614, z_l), 1)
        pygame.draw.line(surf, (175, 175, 170), iso(190, 548, z_l), iso(190, 614, z_l), 1)
    # Atrio central acristalado
    _prisma(surf, 184, 594, 28, 26, 6, 46, COL_BLANCO_TOP, COL_VIDRIO_IZQ, COL_VIDRIO_DER)
    _muro_vidrio_izq(surf, 184, 620, 28, 10, 36, cols=3, filas=4)
    # Ala derecha moderna de 2 pisos con gran ventanal cuadriculado
    _prisma(surf, 200, 574, 80, 74, 6, 40, COL_BLANCO_TOP, COL_BLANCO_IZQ, COL_BLANCO_DER)
    _muro_vidrio_izq(surf, 206, 648, 68, 12, 26, cols=5, filas=3)
    _muro_vidrio_der(surf, 280, 582, 60, 12, 26, cols=4, filas=3)

    # Rótulo "CENTRO R3" en el muro blanco izquierdo
    txt_r3 = _fuente("arial", 9, True).render("CENTRO R3", True, (68, 74, 86))
    rot_r3 = pygame.transform.rotate(txt_r3, -26)
    cx_r, cy_r = iso(158, 614, 38)
    surf.blit(rot_r3, rot_r3.get_rect(center=(cx_r, cy_r)))

    # Jardinera circular frontal + 4 faroles esféricos blancos (como en centro_r3.jpg)
    jx, jy = iso(205, 666, 6)
    pygame.draw.ellipse(surf, (238, 236, 228), (jx - 24, jy - 12, 48, 24))
    pygame.draw.ellipse(surf, COLOR_TINTA, (jx - 24, jy - 12, 48, 24), 2)
    pygame.draw.ellipse(surf, (78, 148, 58), (jx - 19, jy - 10, 38, 18))
    for fx_off, fy_off in [(-12, -3), (9, -2), (-2, -7)]:
        pygame.draw.circle(surf, (150, 95, 195), (jx + fx_off, jy + fy_off), 2)
    for lx_off, ly_off, alt in [(-7, -5, 16), (0, -8, 20), (7, -4, 15), (2, -2, 13)]:
        pygame.draw.line(surf, (110, 118, 128), (jx + lx_off, jy + ly_off), (jx + lx_off, jy + ly_off - alt), 2)
        pygame.draw.circle(surf, (245, 248, 255), (jx + lx_off, jy + ly_off - alt), 4)
        pygame.draw.circle(surf, COLOR_TINTA, (jx + lx_off, jy + ly_off - alt), 4, 1)

    # Baranda metálica frente a la explanada
    pygame.draw.line(surf, (140, 148, 156), iso(135, 684, 14), iso(282, 684, 14), 2)
    for u_p in range(140, 285, 24):
        pygame.draw.line(surf, (120, 128, 136), iso(u_p, 684, 6), iso(u_p, 684, 14), 2)


def _dibujar_edificio_3(surf):
    # Nivel 3: Biblioteca FC / Pabellón Central (foto biblioteca_fc.jpg)
    # 1) Bloque posterior derecho de concreto con paneles de ladrillo rojo
    _prisma(surf, 242, 362, 58, 72, 6, 48, COL_CONCRETO_TOP, COL_CONCRETO_IZQ, COL_CONCRETO_DER)
    _poligono(surf, [iso(300, 376, 30), iso(300, 416, 30), iso(300, 416, 46), iso(300, 376, 46)], COL_LADRILLO_DER, COLOR_TINTA, 1)
    _poligono(surf, [iso(300, 376, 10), iso(300, 416, 10), iso(300, 416, 24), iso(300, 376, 24)], COL_LADRILLO_DER, COLOR_TINTA, 1)

    # 2) Gran muro cortina de vidrio oscuro central
    _prisma(surf, 162, 376, 86, 66, 6, 56, COL_CONCRETO_TOP, COL_VIDRIO_IZQ, COL_VIDRIO_DER)
    _muro_vidrio_izq(surf, 166, 442, 68, 10, 44, cols=6, filas=4)

    # 3) Las icónicas 3 aletas inclinadas de concreto gris claro
    for idx, (u_fin, dz_fin) in enumerate([(234, 58), (218, 63), (202, 68)]):
        v_a = 386 + idx * 17
        du_f = 15
        dv_f = 11
        inclinacion = 13
        _poligono(
            surf,
            [
                iso(u_fin, v_a + dv_f, 6),
                iso(u_fin + du_f, v_a + dv_f, 6),
                iso(u_fin + du_f - inclinacion, v_a + dv_f, 6 + dz_fin),
                iso(u_fin - inclinacion, v_a + dv_f, 6 + dz_fin),
            ],
            COL_CONCRETO_IZQ,
        )
        _poligono(
            surf,
            [
                iso(u_fin + du_f, v_a + dv_f, 6),
                iso(u_fin + du_f, v_a, 6),
                iso(u_fin + du_f - inclinacion, v_a, 6 + dz_fin),
                iso(u_fin + du_f - inclinacion, v_a + dv_f, 6 + dz_fin),
            ],
            COL_CONCRETO_DER,
        )
        _poligono(
            surf,
            [
                iso(u_fin - inclinacion, v_a, 6 + dz_fin),
                iso(u_fin + du_f - inclinacion, v_a, 6 + dz_fin),
                iso(u_fin + du_f - inclinacion, v_a + dv_f, 6 + dz_fin),
                iso(u_fin - inclinacion, v_a + dv_f, 6 + dz_fin),
            ],
            COL_CONCRETO_TOP,
        )

    # 4) Módulo guinda inferior de entrada ("BIBLIOTECA FC") + escalera lateral
    _prisma(surf, 146, 422, 66, 36, 6, 26, (188, 186, 182), COL_GUINDA_IZQ, COL_GUINDA_DER)
    _poligono(surf, [iso(170, 458, 6), iso(190, 458, 6), iso(190, 458, 22), iso(170, 458, 22)], COL_BLANCO_IZQ, COLOR_TINTA, 2)
    _poligono(surf, [iso(174, 458, 6), iso(186, 458, 6), iso(186, 458, 19), iso(174, 458, 19)], (44, 34, 32), COLOR_TINTA, 1)
    txt_bib = _fuente("arial", 9, True).render("BIBLIOTECA FC", True, COLOR_ORO)
    rot_bib = pygame.transform.rotate(txt_bib, -26)
    cx_b, cy_b = iso(180, 458, 26)
    surf.blit(rot_bib, rot_bib.get_rect(center=(cx_b, cy_b)))
    _poligono(surf, [iso(128, 444, 6), iso(146, 444, 6), iso(146, 444, 32), iso(128, 444, 16)], (160, 158, 152))
    pygame.draw.line(surf, (195, 200, 208), iso(128, 446, 18), iso(148, 446, 36), 2)


def _dibujar_edificio_4(surf):
    # Nivel 4: Pabellón de Aulas (edificio ocre/crema de 2 pisos con galerías, pilares, escalera exterior y ladrillo)
    col_crema_top = (244, 232, 184)
    col_crema_izq = (230, 210, 146)
    col_crema_der = (202, 182, 120)
    col_sombra_corredor = (138, 128, 102)
    col_receso = (68, 56, 46)
    col_ladrillo_marron = (144, 78, 64)
    col_baranda = (76, 52, 42)

    # Sendero peatonal de losetas y gradas de acceso al pabellón
    _poligono(
        surf,
        [iso(120, 212, 6), iso(295, 212, 6), iso(295, 244, 6), iso(120, 244, 6)],
        (212, 210, 204),
        (135, 135, 130),
        1,
    )
    # Plataforma/gradas frontales de 2 niveles
    _prisma(surf, 162, 188, 128, 22, 6, 4, (226, 222, 212), (195, 190, 180), (170, 166, 158))

    # Volumen izquierdo más alto (torreón lateral con panel de ladrillo y tanque elevado)
    _prisma(surf, 128, 118, 44, 68, 10, 68, col_crema_top, col_crema_izq, col_crema_der)
    _poligono(
        surf,
        [iso(136, 186, 42), iso(164, 186, 42), iso(164, 186, 66), iso(136, 186, 66)],
        col_ladrillo_marron,
        COLOR_TINTA,
        1,
    )
    # Tanque negro en la azotea izquierda
    _prisma(surf, 140, 132, 14, 14, 78, 13, (54, 58, 64), (36, 40, 46), (26, 28, 34))

    # Bloque posterior principal del pabellón (paredes internas sombreadas de las galerías)
    _prisma(surf, 168, 92, 118, 86, 10, 66, col_crema_top, col_sombra_corredor, col_crema_der)

    # Detalles de la galería sombreada (puertas de aulas y celosías oscuras en ambos pisos)
    for u_puerta in (186, 220, 254):
        # Piso 1: puerta + celosía superior
        _poligono(surf, [iso(u_puerta, 178, 10), iso(u_puerta + 16, 178, 10), iso(u_puerta + 16, 178, 30), iso(u_puerta, 178, 30)], col_receso, COLOR_TINTA, 1)
        _poligono(surf, [iso(u_puerta - 2, 178, 32), iso(u_puerta + 18, 178, 32), iso(u_puerta + 18, 178, 39), iso(u_puerta - 2, 178, 39)], (56, 46, 38), COLOR_TINTA, 1)
        # Piso 2: puerta + celosía superior
        _poligono(surf, [iso(u_puerta, 178, 44), iso(u_puerta + 16, 178, 44), iso(u_puerta + 16, 178, 62), iso(u_puerta, 178, 62)], col_receso, COLOR_TINTA, 1)
        _poligono(surf, [iso(u_puerta - 2, 178, 64), iso(u_puerta + 18, 178, 64), iso(u_puerta + 18, 178, 71), iso(u_puerta - 2, 178, 71)], (56, 46, 38), COLOR_TINTA, 1)

    # Costado derecho (u = 286): paneles de ladrillo marrón + ventana + celosías
    _poligono(surf, [iso(286, 108, 20), iso(286, 152, 20), iso(286, 152, 42), iso(286, 108, 42)], col_ladrillo_marron, COLOR_TINTA, 1)
    _poligono(surf, [iso(286, 114, 24), iso(286, 146, 24), iso(286, 146, 38), iso(286, 114, 38)], COL_VIDRIO_DER, COLOR_TINTA, 1)
    _poligono(surf, [iso(286, 108, 52), iso(286, 152, 52), iso(286, 152, 62), iso(286, 108, 62)], (56, 46, 38), COLOR_TINTA, 1)

    # Losa del 2do piso y losa del techo sobresaliendo hacia v = 196 (formando los pasillos abiertos)
    _prisma(surf, 168, 176, 118, 22, 40, 5, col_crema_top, col_crema_izq, col_crema_der)
    _prisma(surf, 168, 176, 118, 22, 72, 6, col_crema_top, col_crema_izq, col_crema_der)

    # Barandas horizontales marrón oscuro del 2do piso (entre los pilares)
    for z_b in (49, 54):
        pygame.draw.line(surf, col_baranda, iso(176, 196, z_b), iso(282, 196, z_b), 2)

    # 3 pilares cuadrados frontales de concreto crema con zócalo rojizo en la base
    for u_pilar in (172, 224, 278):
        _prisma(surf, u_pilar, 190, 8, 8, 10, 62, col_crema_top, col_crema_izq, col_crema_der)
        pygame.draw.line(surf, (175, 58, 48), iso(u_pilar, 198, 11), iso(u_pilar + 8, 198, 11), 2)

    # Pared blanca intermedia + icónica escalera exterior volada subiendo al 2do piso
    _prisma(surf, 148, 184, 30, 6, 24, 24, COL_BLANCO_TOP, COL_BLANCO_IZQ, COL_BLANCO_DER)
    _poligono(
        surf,
        [
            iso(136, 196, 20),
            iso(178, 196, 40),
            iso(178, 196, 46),
            iso(136, 196, 26),
        ],
        col_crema_izq,
    )
    _poligono(
        surf,
        [
            iso(136, 190, 26),
            iso(178, 190, 46),
            iso(178, 196, 46),
            iso(136, 196, 26),
        ],
        col_crema_top,
    )
    # Baranda oscura de la escalera exterior
    pygame.draw.line(surf, col_baranda, iso(136, 196, 26), iso(136, 196, 35), 2)
    pygame.draw.line(surf, col_baranda, iso(178, 196, 46), iso(178, 196, 55), 2)
    pygame.draw.line(surf, col_baranda, iso(136, 196, 35), iso(178, 196, 55), 2)
    pygame.draw.line(surf, col_baranda, iso(136, 196, 31), iso(178, 196, 51), 2)

    # Tacho de basura verde oscuro + poste de luz junto al sendero (como en la foto)
    bx, by = iso(248, 224, 6)
    pygame.draw.ellipse(surf, (38, 72, 54), (bx - 5, by - 12, 10, 12))
    pygame.draw.ellipse(surf, COLOR_TINTA, (bx - 5, by - 12, 10, 12), 1)
    px_l, py_l = iso(286, 218, 6)
    pygame.draw.line(surf, (135, 142, 150), (px_l, py_l), (px_l, py_l - 26), 2)
    pygame.draw.line(surf, (135, 142, 150), (px_l, py_l - 26), (px_l - 6, py_l - 25), 2)


def _dibujar_edificio_5(surf):
    # Nivel 5: Pabellón de Facultad (foto pabellon_facultad.jpg — 4 pisos concreto y ladrillo + sendero + quiosco)
    # Sendero peatonal de concreto hacia la avenida
    _poligono(
        surf,
        [iso(484, 214, 6), iso(518, 214, 6), iso(518, 272, 6), iso(484, 272, 6)],
        (218, 214, 206),
        (135, 135, 130),
        1,
    )

    # Cuerpo principal de 4 pisos en concreto gris claro
    _prisma(surf, 402, 70, 140, 128, 6, 98, COL_CONCRETO_TOP, COL_CONCRETO_IZQ, COL_CONCRETO_DER)
    # Torreón de ladrillo rojo en la esquina superior izquierda
    _prisma(surf, 456, 78, 44, 44, 104, 22, (165, 76, 58), COL_LADRILLO_IZQ, COL_LADRILLO_DER)
    # Panel lateral de ladrillo rojo en el bloque principal
    _poligono(surf, [iso(512, 198, 40), iso(542, 198, 40), iso(542, 198, 102), iso(512, 198, 102)], COL_LADRILLO_IZQ, COLOR_TINTA, 2)

    # Franjas corridas horizontales de ventanas oscuras por piso (pisos 1 a 4)
    for z_piso in (14, 37, 60, 83):
        _muro_vidrio_izq(surf, 408, 198, 98, z_piso, 13, cols=6, filas=1)
        _muro_vidrio_der(surf, 542, 80, 108, z_piso, 13, cols=5, filas=1)

    # Pórtico central alto de concreto
    _prisma(surf, 478, 194, 38, 20, 6, 58, COL_CONCRETO_TOP, COL_CONCRETO_IZQ, COL_CONCRETO_DER)
    _poligono(surf, [iso(484, 214, 6), iso(510, 214, 6), iso(510, 214, 44), iso(484, 214, 44)], COL_LADRILLO_IZQ, COLOR_TINTA, 2)
    _poligono(surf, [iso(490, 214, 6), iso(504, 214, 6), iso(504, 214, 26), iso(490, 214, 26)], (35, 38, 44))

    # Ala blanca baja extendiéndose hacia la derecha
    _prisma(surf, 520, 146, 78, 76, 6, 35, COL_BLANCO_TOP, COL_BLANCO_IZQ, COL_BLANCO_DER)
    _poligono(surf, [iso(520, 222, 6), iso(598, 222, 6), iso(598, 222, 18), iso(520, 222, 18)], COL_LADRILLO_IZQ, COLOR_TINTA, 1)
    _poligono(surf, [iso(526, 222, 18), iso(592, 222, 18), iso(592, 222, 33), iso(526, 222, 33)], COL_BLANCO_IZQ, COLOR_TINTA, 1)
    txt_fac = _fuente("arial", 11, True).render("FACULTAD", True, COL_GUINDA_IZQ)
    rot_fac = pygame.transform.rotate(txt_fac, -26)
    cx_f, cy_f = iso(559, 222, 26)
    surf.blit(rot_fac, rot_fac.get_rect(center=(cx_f, cy_f)))

    # Pequeño quiosco azul/blanco al costado derecho (completamente dentro del cuadro)
    _prisma(surf, 602, 194, 22, 22, 6, 20, (242, 245, 250), (62, 128, 195), (48, 102, 162))
    _prisma(surf, 600, 192, 26, 26, 26, 4, (250, 252, 255), (220, 226, 234), (196, 204, 214))


def _construir_fondo_cache():
    surf = pygame.Surface((ANCHO, ALTO))
    _dibujar_calzada_y_bloques(surf)

    # Árboles de fondo/laterales
    for u, v, esc in [
        (-75, 420, 1.0), (-45, 465, 0.9), (65, 220, 0.95),
        (55, 420, 1.05), (55, 485, 0.95), (65, 620, 1.1), (105, 665, 0.9),
        (240, 745, 1.15), (305, 765, 1.0), (575, 725, 1.05),
        (615, 695, 1.0), (655, 650, 1.1),
        (395, 130, 1.1), (632, 125, 1.15), (650, 175, 1.05),
    ]:
        _dibujar_arbol(surf, u, v, esc)

    # Los 5 pabellones reales dibujados en isométrico (de atrás hacia adelante)
    _dibujar_edificio_4(surf)
    _dibujar_edificio_3(surf)
    _dibujar_edificio_5(surf)
    _dibujar_edificio_2(surf)
    _dibujar_edificio_1(surf)

    # Arbustos frontales junto al Edificio 5 y en jardines
    for u, v in [
        (405, 252), (430, 264), (455, 276),
        (560, 245), (585, 238), (610, 232),
        (638, 225),
    ]:
        _dibujar_arbusto(surf, u, v, flores=True)

    return surf


def _obtener_fondo_cache():
    global _FONDO_CACHE
    if _FONDO_CACHE is None:
        _FONDO_CACHE = _construir_fondo_cache()
    return _FONDO_CACHE


def _dibujar_texto_contorno(surf, texto, fuente, centro_o_pos, color_texto, color_borde=COLOR_TINTA, grosor=2, centrado=False, sombra=True):
    superficie_texto = fuente.render(texto, True, color_texto)
    superficie_borde = fuente.render(texto, True, color_borde)
    if centrado:
        rect = superficie_texto.get_rect(center=centro_o_pos)
    else:
        rect = superficie_texto.get_rect(topleft=centro_o_pos)

    if sombra:
        superficie_sombra = fuente.render(texto, True, (15, 20, 35))
        surf.blit(superficie_sombra, (rect.x + 2, rect.y + 3))

    for dx in range(-grosor, grosor + 1):
        for dy in range(-grosor, grosor + 1):
            if dx * dx + dy * dy <= grosor * grosor + 1 and (dx != 0 or dy != 0):
                surf.blit(superficie_borde, (rect.x + dx, rect.y + dy))
    surf.blit(superficie_texto, rect)
    return rect


def _dibujar_estrella(surf, cx, cy, radio, color_relleno, color_borde=COLOR_TINTA):
    puntos = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = radio if i % 2 == 0 else radio * 0.44
        puntos.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    pygame.draw.polygon(surf, color_relleno, puntos)
    pygame.draw.polygon(surf, color_borde, puntos, 2)


def _dibujar_badge_nivel(
    surf, numero, centro, estrellas, completado, hovered, seleccionado, tick
):
    cx, cy = centro
    radio_ext = 25 if (hovered or seleccionado) else 22
    pulso = 2 * math.sin(tick * 0.08) if (hovered or seleccionado) else 0
    r = int(radio_ext + pulso)

    pygame.draw.circle(surf, (20, 25, 35), (cx + 2, cy + 4), r + 2)
    color_anillo = COLOR_ORO if (hovered or seleccionado) else (238, 240, 244)
    pygame.draw.circle(surf, COLOR_TINTA, (cx, cy), r + 3)
    pygame.draw.circle(surf, color_anillo, (cx, cy), r)
    pygame.draw.circle(surf, COLOR_TINTA, (cx, cy), r - 5)

    if numero == 5 and not completado:
        color_int = (232, 48, 38)
    elif completado:
        color_int = (96, 206, 36)
    else:
        color_int = (118, 212, 44)
    pygame.draw.circle(surf, color_int, (cx, cy), r - 6)

    pygame.draw.arc(
        surf,
        (255, 255, 255),
        (cx - r + 9, cy - r + 9, (r - 9) * 2, (r - 9) * 2),
        math.radians(35),
        math.radians(145),
        2,
    )

    _dibujar_texto_contorno(
        surf,
        str(numero),
        _fuente("arial", 21, True),
        (cx, cy),
        COLOR_ORO if numero != 5 or completado else COLOR_BLANCO,
        COLOR_TINTA,
        grosor=2,
        centrado=True,
        sombra=False,
    )

    offsets = [(-38, 12), (-21, 29), (0, 37), (21, 29), (38, 12)]
    for idx, (ox_e, oy_e) in enumerate(offsets):
        color = COLOR_ORO if idx < estrellas else COLOR_ESTRELLA_VACIA
        _dibujar_estrella(surf, cx + ox_e, cy + oy_e, 8, color)


def obtener_nivel_en_posicion(pos_mouse):
    mx, my = pos_mouse
    for numero, (cx, cy) in CENTROS_NIVELES.items():
        if math.hypot(mx - cx, my - cy) <= 44:
            return numero
    for numero, rect in HITBOX_PABELLONES.items():
        if rect.collidepoint(mx, my):
            return numero
    return None


def rect_boton_controles():
    return pygame.Rect(18, ALTO - 58, 195, 42)


def dibujar_portada(
    surf,
    niveles,
    puntaje_total,
    estrellas_por_nivel,
    mejores_puntajes,
    nivel_seleccionado,
    pos_mouse,
    mostrar_controles,
    tick,
):
    fondo = _obtener_fondo_cache()
    surf.blit(fondo, (0, 0))

    hovered = obtener_nivel_en_posicion(pos_mouse)
    activo = hovered if hovered is not None else nivel_seleccionado

    _dibujar_texto_contorno(
        surf,
        "PUNTAJE TOTAL",
        _fuente("georgia", 24, True),
        (20, 14),
        COLOR_TITULO_AZUL,
        COLOR_TINTA,
        grosor=3,
    )
    texto_score = " ".join(f"{puntaje_total:03d}")
    _dibujar_texto_contorno(
        surf,
        texto_score,
        _fuente("arial", 28, True),
        (46, 46),
        COLOR_ORO,
        COLOR_TINTA,
        grosor=3,
    )

    panel_titulo = pygame.Rect(ANCHO - 285, 10, 270, 64)
    pygame.draw.rect(
        surf, COLOR_TINTA, panel_titulo.move(4, 4), border_radius=8
    )
    pygame.draw.rect(surf, (252, 248, 238), panel_titulo, border_radius=8)
    pygame.draw.rect(surf, COLOR_TINTA, panel_titulo, 3, border_radius=10)
    titulo = _fuente("consolas", 18, True).render(
        "¿ERA IMPRESO?!", True, (29, 78, 216)
    )
    surf.blit(
        titulo,
        titulo.get_rect(center=(panel_titulo.centerx, panel_titulo.y + 23)),
    )
    sub = _fuente("consolas", 11, True).render(
        "El rumor de la Facultad", True, COLOR_TINTA
    )
    surf.blit(
        sub,
        sub.get_rect(center=(panel_titulo.centerx, panel_titulo.y + 48)),
    )

    for numero in sorted(niveles.keys()):
        estrellas = estrellas_por_nivel.get(numero, 0)
        completado = estrellas > 0
        _dibujar_badge_nivel(
            surf,
            numero,
            CENTROS_NIVELES[numero],
            estrellas,
            completado,
            hovered == numero,
            activo == numero,
            tick,
        )

    btn = rect_boton_controles()
    btn_hover = btn.collidepoint(pos_mouse)
    pygame.draw.rect(surf, COLOR_TINTA, btn.move(4, 4), border_radius=8)
    pygame.draw.rect(
        surf,
        COLOR_BOTON_VERDE_HOVER if btn_hover else COLOR_BOTON_VERDE,
        btn,
        border_radius=8,
    )
    pygame.draw.rect(surf, COLOR_TINTA, btn, 3, border_radius=8)
    texto_btn = _fuente("consolas", 18, True).render(
        "CONTROLES", True, (252, 248, 238)
    )
    surf.blit(texto_btn, texto_btn.get_rect(center=btn.center))

    if activo in niveles:
        info = niveles[activo]
        tarjeta = pygame.Rect(ANCHO - 430, ALTO - 86, 412, 70)
        pygame.draw.rect(surf, COLOR_TINTA, tarjeta.move(4, 4), border_radius=8)
        pygame.draw.rect(surf, (252, 248, 238), tarjeta, border_radius=8)
        pygame.draw.rect(surf, COLOR_TINTA, tarjeta, 3, border_radius=8)

        titulo_niv = _fuente("arial", 15, True).render(
            info["nombre"], True, (29, 78, 216)
        )
        surf.blit(titulo_niv, (tarjeta.x + 12, tarjeta.y + 7))

        desc = DESCRIPCIONES_NIVELES.get(activo, info["escenario"].nombre)
        txt_desc = _fuente("arial", 12, False).render(desc, True, COLOR_TINTA)
        surf.blit(txt_desc, (tarjeta.x + 12, tarjeta.y + 27))

        mejor = mejores_puntajes.get(activo, 0)
        pie = _fuente("arial", 10, True).render(
            f"Meta: {info['meta_dinero']} Pts | Tiempo: {info['duracion']}s | Récord: {mejor} Pts — Clic o [ENTER]",
            True,
            COLOR_VERDE,
        )
        surf.blit(pie, (tarjeta.x + 12, tarjeta.y + 47))

    if mostrar_controles:
        _dibujar_modal_controles(surf)


def _dibujar_modal_controles(surf):
    velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
    velo.fill((15, 22, 35, 165))
    surf.blit(velo, (0, 0))

    modal = pygame.Rect(130, 80, ANCHO - 260, ALTO - 160)
    pygame.draw.rect(surf, (252, 248, 238), modal, border_radius=12)
    pygame.draw.rect(surf, COLOR_TINTA, modal, 3, border_radius=12)

    titulo = _fuente("consolas", 24, True).render(
        "CÓMO JUGAR", True, (29, 78, 216)
    )
    surf.blit(titulo, titulo.get_rect(center=(modal.centerx, modal.y + 38)))

    lineas = [
        ("Moverse: [A / D] o Flechas  |  Escaleras: [W / S]", COLOR_TINTA),
        ("Esparcir rumor: [ESPACIO] cerca de un estudiante", COLOR_TINTA),
        (
            "Cuando 3 estudiantes crean el rumor, irán juntos al destino (+10 Pts).",
            COLOR_VERDE,
        ),
        (
            "Objetos [E]: Puerta bloqueada  |  Caja Eléctrica (apagón 6s)  |  Hoja del curso",
            COLOR_AMBAR,
        ),
        (
            "¡Cuidado! Hablar o forzar puertas frente a Profes o Cámaras da FALTAS (3 = derrota).",
            COLOR_ROJO,
        ),
        (
            "En el juego: [ESC] vuelve a este mapa de niveles.",
            COLOR_TINTA,
        ),
        (
            "Haz clic o pulsa [ESC] / [ESPACIO] para cerrar",
            COLOR_TINTA,
        ),
    ]
    y = modal.y + 92
    for texto, color in lineas:
        imagen = _fuente("arial", 14, True).render(texto, True, color)
        surf.blit(imagen, imagen.get_rect(center=(modal.centerx, y)))
        y += 42
