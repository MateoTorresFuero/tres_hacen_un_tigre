import math
import pygame

from config import COLOR_TINTA


def _oscilar(fase, amplitud):
    return math.sin(fase) * amplitud


def dibujar_personaje(
    surf,
    x,
    y,
    *,
    escala=1.0,
    direccion=1,
    fase_paso=0.0,
    piel=(240, 200, 165),
    color_pelo=(45, 35, 30),
    estilo_pelo="corto",
    color_camisa=(60, 120, 190),
    color_camisa_sec=None,
    tipo_torso="polera",
    color_pantalon=(45, 55, 78),
    color_zapatos=(38, 34, 34),
    mochila=None,
    lentes=None,
    vello_facial=None,
    gorra=None,
    expresion="normal",
    accesorio_mano=None,
    brillo_rumor=False,
    rostro_frontal=False,
    factor_ancho=1.0,
    color_corbata=None,
):
    cx = int(round(x))
    cy = int(round(y))
    dir_x = 1 if direccion >= 0 else -1

    # Medidas proporcionales (ancladas en los pies y = cy)
    paso = _oscilar(fase_paso, 5.0 * escala) if fase_paso != 0 else 0.0
    rebote = abs(_oscilar(fase_paso, 1.8 * escala)) if fase_paso != 0 else 0.0

    ancho_torso = int(round(22 * escala * factor_ancho))
    alto_torso = int(round(24 * escala))
    alto_piernas = int(round(16 * escala))
    radio_cabeza = int(round(11 * escala))

    y_cadera = cy - alto_piernas - int(round(rebote))
    y_hombro = y_cadera - alto_torso
    y_cabeza = y_hombro - radio_cabeza + int(round(1 * escala))

    # Sombra en el suelo
    ancho_sombra = int(round(26 * escala * factor_ancho))
    pygame.draw.ellipse(
        surf,
        (170, 166, 154),
        (cx - ancho_sombra // 2, cy - 3, ancho_sombra, 6),
    )

    if brillo_rumor:
        s_brillo = pygame.Surface((int(46 * escala), int(72 * escala)), pygame.SRCALPHA)
        pygame.draw.ellipse(
            s_brillo,
            (255, 165, 40, 55),
            (0, 0, s_brillo.get_width(), s_brillo.get_height()),
        )
        surf.blit(s_brillo, (cx - s_brillo.get_width() // 2, y_cabeza - radio_cabeza - 6))

    # Piernas y zapatos (pierna trasera primero)
    extra_anchura = max(0.0, factor_ancho - 1.0)
    ancho_pierna = max(5, int(round(7 * escala * (1.0 + extra_anchura * 0.45))))
    sep_pierna = int(round(4 * escala * (1.0 + extra_anchura * 0.85)))
    for signo, factor in ((-1, -1), (1, 1)):
        px = cx + signo * sep_pierna + int(round(paso * factor * 0.65))
        py_pie = cy - (int(round(max(0.0, -paso * factor) * 0.35)))
        rect_pierna = pygame.Rect(px - ancho_pierna // 2, y_cadera - 2, ancho_pierna, py_pie - y_cadera)
        pygame.draw.rect(surf, color_pantalon, rect_pierna, border_radius=2)
        pygame.draw.rect(surf, COLOR_TINTA, rect_pierna, 1, border_radius=2)

        zap_w = ancho_pierna + int(round(4 * escala))
        zap_x = px - ancho_pierna // 2 if dir_x > 0 else px - zap_w + ancho_pierna // 2
        rect_zap = pygame.Rect(zap_x, py_pie - int(round(5 * escala)), zap_w, int(round(5 * escala)))
        pygame.draw.rect(surf, color_zapatos, rect_zap, border_radius=2)
        pygame.draw.rect(surf, COLOR_TINTA, rect_zap, 1, border_radius=2)

    # Mochila detrás del torso
    if mochila is not None:
        lado_esp = -dir_x
        mx = cx + lado_esp * (ancho_torso // 2 - 2) - (int(round(9 * escala)) if lado_esp < 0 else 0)
        rect_mochila = pygame.Rect(mx, y_hombro + int(round(3 * escala)), int(round(9 * escala)), int(round(17 * escala)))
        pygame.draw.rect(surf, mochila, rect_mochila, border_radius=3)
        pygame.draw.rect(surf, COLOR_TINTA, rect_mochila, 2, border_radius=3)
        pygame.draw.line(
            surf,
            COLOR_TINTA,
            (rect_mochila.x + 2, rect_mochila.y + int(round(6 * escala))),
            (rect_mochila.right - 2, rect_mochila.y + int(round(6 * escala))),
            1,
        )

    # Brazo trasero
    brazo_w = max(4, int(round(6 * escala)))
    brazo_h = int(round(17 * escala))
    bx_tras = cx - dir_x * (ancho_torso // 2) - int(round(paso * 0.55)) - brazo_w // 2
    rect_b_tras = pygame.Rect(bx_tras, y_hombro + 3, brazo_w, brazo_h)
    pygame.draw.rect(surf, color_camisa, rect_b_tras, border_radius=3)
    pygame.draw.rect(surf, COLOR_TINTA, rect_b_tras, 1, border_radius=3)
    pygame.draw.circle(surf, piel, (rect_b_tras.centerx, rect_b_tras.bottom), max(2, int(round(3 * escala))))

    # Capa trasera del cabello (melena lacia a la altura de cuello/hombros)
    if estilo_pelo == "melena_lacia":
        if rostro_frontal:
            y_top_m = y_cabeza - radio_cabeza - 2
            y_bot_m = y_hombro + int(round(5 * escala))
            poligono_melena = [
                (cx - radio_cabeza - int(round(3 * escala)), y_bot_m),
                (cx - radio_cabeza - int(round(4 * escala)), y_cabeza - 2),
                (cx - radio_cabeza + 1, y_top_m + 3),
                (cx, y_top_m),
                (cx + radio_cabeza - 1, y_top_m + 3),
                (cx + radio_cabeza + int(round(4 * escala)), y_cabeza - 2),
                (cx + radio_cabeza + int(round(3 * escala)), y_bot_m),
            ]
            pygame.draw.polygon(surf, color_pelo, poligono_melena)
            pygame.draw.line(surf, (56, 54, 64), (cx - radio_cabeza - 1, y_cabeza + 1), (cx - radio_cabeza - 1, y_bot_m - 2), 1)
            pygame.draw.line(surf, (56, 54, 64), (cx + radio_cabeza + 1, y_cabeza + 1), (cx + radio_cabeza + 1, y_bot_m - 2), 1)
            pygame.draw.polygon(surf, COLOR_TINTA, poligono_melena, 1)
        else:
            ancho_melena = radio_cabeza + int(round(8 * escala))
            x_melena = (cx - ancho_melena + int(round(3 * escala))) if dir_x > 0 else (cx - int(round(3 * escala)))
            y_top_melena = y_cabeza - radio_cabeza + 1
            y_bot_melena = y_hombro + int(round(6 * escala))
            rect_melena = pygame.Rect(x_melena, y_top_melena, ancho_melena, y_bot_melena - y_top_melena)
            pygame.draw.rect(surf, color_pelo, rect_melena, border_radius=5)
            for offset_x in (int(round(4 * escala)), ancho_melena - int(round(5 * escala))):
                lx = rect_melena.x + offset_x
                pygame.draw.line(surf, (58, 56, 68), (lx, y_top_melena + 5), (lx, y_bot_melena - 2), 1)
            pygame.draw.rect(surf, COLOR_TINTA, rect_melena, 1, border_radius=5)

    # Torso / Ropa
    extra_largo = int(round(4 * escala)) if tipo_torso == "polo_largo" else 0
    radio_torso = 9 if factor_ancho > 1.15 else 5
    rect_torso = pygame.Rect(cx - ancho_torso // 2, y_hombro, ancho_torso, alto_torso + extra_largo)
    pygame.draw.rect(surf, color_camisa, rect_torso, border_radius=radio_torso)

    sec = color_camisa_sec or (245, 245, 248)
    if tipo_torso == "saco":
        # Camisa interior en V + corbata/corbatín
        corbata_col = color_corbata or ((180, 45, 55) if color_camisa != (139, 90, 43) else (155, 50, 40))
        if rostro_frontal:
            tri = [
                (cx - int(round(6 * escala)), y_hombro + 1),
                (cx + int(round(6 * escala)), y_hombro + 1),
                (cx, y_hombro + int(round(16 * escala))),
            ]
            x_corbata, x_punta = cx, cx
        else:
            tri = [
                (cx - int(round(5 * escala)), y_hombro + 1),
                (cx + int(round(5 * escala)), y_hombro + 1),
                (cx + dir_x * int(round(2 * escala)), y_hombro + int(round(15 * escala))),
            ]
            x_corbata = cx + dir_x * int(round(1 * escala))
            x_punta = cx + dir_x * int(round(2 * escala))
        pygame.draw.polygon(surf, sec, tri)
        pygame.draw.polygon(surf, COLOR_TINTA, tri, 1)
        pygame.draw.line(
            surf,
            corbata_col,
            (x_corbata, y_hombro + 3),
            (x_punta, y_hombro + int(round(13 * escala))),
            max(2, int(round(3 * escala))),
        )
    elif tipo_torso == "polera":
        # Cuello de polera / cordones + bolsillo frontal
        pygame.draw.arc(
            surf,
            sec,
            (cx - int(round(7 * escala)), y_hombro - 2, int(round(14 * escala)), int(round(8 * escala))),
            math.pi,
            2 * math.pi,
            2,
        )
        bolsillo = pygame.Rect(cx - int(round(7 * escala)), y_cadera - int(round(8 * escala)), int(round(14 * escala)), int(round(6 * escala)))
        pygame.draw.rect(surf, sec, bolsillo, 1, border_radius=2)
    elif tipo_torso == "camisa":
        # Cuello blanco + franja vertical de botones
        pygame.draw.polygon(
            surf,
            (245, 247, 250),
            [
                (cx - int(round(5 * escala)), y_hombro),
                (cx + int(round(5 * escala)), y_hombro),
                (cx, y_hombro + int(round(6 * escala))),
            ],
        )
        pygame.draw.line(
            surf,
            COLOR_TINTA,
            (cx + dir_x * int(round(2 * escala)), y_hombro + 5),
            (cx + dir_x * int(round(2 * escala)), y_cadera - 2),
            1,
        )
    elif tipo_torso == "chaqueta":
        # Chaqueta estilo entrenador (cuello alto blanco + cinturón blanco sin salirse de bordes redondeados)
        margen_x = 4 if factor_ancho > 1.15 else 2
        pygame.draw.rect(
            surf,
            sec,
            (rect_torso.x + margen_x, y_hombro + 1, rect_torso.width - 2 * margen_x, int(round(4 * escala))),
            border_radius=2,
        )
        pygame.draw.rect(
            surf,
            sec,
            (rect_torso.x + 2, y_cadera - int(round(7 * escala)), rect_torso.width - 4, int(round(4 * escala))),
            border_radius=2,
        )
        pygame.draw.line(
            surf,
            sec,
            (cx + dir_x * int(round(2 * escala)), y_hombro + 3),
            (cx + dir_x * int(round(2 * escala)), y_cadera - 4),
            2,
        )
    elif tipo_torso == "polo_largo":
        # Cuello redondo y doblez sutil del polo largo
        pygame.draw.arc(
            surf,
            sec,
            (cx - int(round(6 * escala)), y_hombro - 2, int(round(12 * escala)), int(round(7 * escala))),
            math.pi,
            2 * math.pi,
            2,
        )
        pygame.draw.line(
            surf,
            sec,
            (rect_torso.x + 2, rect_torso.bottom - int(round(4 * escala))),
            (rect_torso.right - 2, rect_torso.bottom - int(round(4 * escala))),
            1,
        )
    elif tipo_torso == "sobrecamisa":
        # Sobrecamisa abierta dejando ver polo interior (color_camisa_sec)
        ancho_polo = int(round(10 * escala))
        px_polo = cx + dir_x * int(round(1 * escala)) - ancho_polo // 2
        pygame.draw.rect(
            surf,
            sec,
            (px_polo, y_hombro + 1, ancho_polo, alto_torso - 2),
        )
        pygame.draw.line(surf, COLOR_TINTA, (px_polo, y_hombro + 1), (px_polo, y_cadera - 1), 1)
        pygame.draw.line(surf, COLOR_TINTA, (px_polo + ancho_polo, y_hombro + 1), (px_polo + ancho_polo, y_cadera - 1), 1)

    pygame.draw.rect(surf, COLOR_TINTA, rect_torso, 2, border_radius=radio_torso)

    # Brazo delantero + accesorio en mano
    desp_b = int(round(paso * 0.65))
    bx_del = cx + dir_x * (ancho_torso // 2 - int(round(2 * escala))) + desp_b - brazo_w // 2
    if expresion == "hablando":
        # Brazo levantado haciendo gesto al hablar
        rect_b_del = pygame.Rect(bx_del, y_hombro + 2, brazo_w, int(round(12 * escala)))
        pygame.draw.rect(surf, color_camisa, rect_b_del, border_radius=3)
        pygame.draw.rect(surf, COLOR_TINTA, rect_b_del, 1, border_radius=3)
        mano_pos = (rect_b_del.centerx + dir_x * 4, rect_b_del.bottom - 2)
    else:
        rect_b_del = pygame.Rect(bx_del, y_hombro + 3, brazo_w, brazo_h)
        pygame.draw.rect(surf, color_camisa, rect_b_del, border_radius=3)
        pygame.draw.rect(surf, COLOR_TINTA, rect_b_del, 1, border_radius=3)
        mano_pos = (rect_b_del.centerx, rect_b_del.bottom)

    pygame.draw.circle(surf, piel, mano_pos, max(2, int(round(3 * escala))))
    pygame.draw.circle(surf, COLOR_TINTA, mano_pos, max(2, int(round(3 * escala))), 1)

    if accesorio_mano is not None:
        _dibujar_accesorio(surf, mano_pos, dir_x, escala, accesorio_mano)

    # Cabeza (más ancha si factor_ancho > 1.15, o más delgada/ovalada si factor_ancho < 0.95)
    if factor_ancho > 1.15:
        extra_c = int(round((3 if factor_ancho >= 1.5 else 2) * escala))
        rect_cabeza = pygame.Rect(
            cx - radio_cabeza - extra_c,
            y_cabeza - radio_cabeza,
            (radio_cabeza + extra_c) * 2,
            radio_cabeza * 2,
        )
        pygame.draw.ellipse(surf, piel, rect_cabeza)
        pygame.draw.ellipse(surf, COLOR_TINTA, rect_cabeza, 2)
    elif factor_ancho < 0.95:
        ajuste_x = int(round(2 * escala))
        ajuste_y = int(round(1 * escala))
        rect_cabeza = pygame.Rect(
            cx - (radio_cabeza - ajuste_x),
            y_cabeza - (radio_cabeza + ajuste_y),
            (radio_cabeza - ajuste_x) * 2,
            (radio_cabeza + ajuste_y) * 2,
        )
        pygame.draw.ellipse(surf, piel, rect_cabeza)
        pygame.draw.ellipse(surf, COLOR_TINTA, rect_cabeza, 2)
    else:
        pygame.draw.circle(surf, piel, (cx, y_cabeza), radio_cabeza)
        pygame.draw.circle(surf, COLOR_TINTA, (cx, y_cabeza), radio_cabeza, 2)

    # Ojos mirando hacia dir_x (o centrados en rostro_frontal)
    ojo_y = y_cabeza - int(round(1 * escala))
    if rostro_frontal:
        ojo_x1 = cx - int(round(4 * escala))
        ojo_x2 = cx + int(round(4 * escala))
    else:
        ojo_x1 = cx + dir_x * int(round(2 * escala))
        ojo_x2 = cx + dir_x * int(round(6 * escala))
    r_ojo = max(1, int(round(1.8 * escala)))
    for ox in (ojo_x1, ojo_x2):
        pygame.draw.circle(surf, COLOR_TINTA, (ox, ojo_y), r_ojo)

    # Cejas según expresión
    if expresion == "alerta":
        pygame.draw.line(surf, COLOR_TINTA, (ojo_x1 - 2, ojo_y - 5), (ojo_x1 + 2, ojo_y - 3), 2)
        pygame.draw.line(surf, COLOR_TINTA, (ojo_x2 - 2, ojo_y - 3), (ojo_x2 + 2, ojo_y - 5), 2)
    elif expresion == "triste":
        pygame.draw.line(surf, COLOR_TINTA, (ojo_x1 - 2, ojo_y - 3), (ojo_x1 + 2, ojo_y - 5), 1)
        pygame.draw.line(surf, COLOR_TINTA, (ojo_x2 - 2, ojo_y - 5), (ojo_x2 + 2, ojo_y - 3), 1)

    # Boca según expresión
    boca_x = cx if rostro_frontal else (cx + dir_x * int(round(4 * escala)))
    boca_y = y_cabeza + int(round(5 * escala))
    if expresion == "hablando":
        pygame.draw.ellipse(surf, (175, 65, 65), (boca_x - 3, boca_y - 2, 6, 4))
        pygame.draw.ellipse(surf, COLOR_TINTA, (boca_x - 3, boca_y - 2, 6, 4), 1)
    elif expresion == "feliz":
        pygame.draw.lines(
            surf,
            COLOR_TINTA,
            False,
            [(boca_x - 4, boca_y - 1), (boca_x, boca_y + 1), (boca_x + 4, boca_y - 1)],
            2,
        )
    elif expresion == "triste":
        pygame.draw.line(surf, COLOR_TINTA, (boca_x - 3, boca_y), (boca_x + 3, boca_y), 2)
    else:
        pygame.draw.line(surf, COLOR_TINTA, (boca_x - 2, boca_y), (boca_x + 2, boca_y), 1)

    # Bigote / barba
    if vello_facial == "bigote":
        pygame.draw.arc(surf, color_pelo, (boca_x - 5, boca_y - 4, 10, 5), 0, math.pi, 2)
    elif vello_facial == "barba":
        pygame.draw.arc(
            surf,
            color_pelo,
            (cx - radio_cabeza + 2, y_cabeza - 1, (radio_cabeza - 2) * 2, radio_cabeza + 2),
            math.pi + 0.3,
            2 * math.pi - 0.3,
            3,
        )

    # Lentes (cristal claro transparente y montura marrón/metálica)
    if lentes == "rect":
        col_marco = (128, 92, 66)
        for lx in (ojo_x1, ojo_x2):
            pygame.draw.rect(surf, (244, 250, 255), (lx - 3, ojo_y - 2, 6, 5))
            pygame.draw.rect(surf, COLOR_TINTA, (lx, ojo_y, 2, 2))
            pygame.draw.rect(surf, col_marco, (lx - 3, ojo_y - 3, 7, 6), 1)
        pygame.draw.line(surf, col_marco, (ojo_x1 + 3, ojo_y - 1), (ojo_x2 - 3, ojo_y - 1), 1)
    elif lentes == "redondos":
        rad_l = max(3, int(round(3.5 * escala)))
        col_marco = (115, 86, 62)
        for lx in (ojo_x1, ojo_x2):
            pygame.draw.circle(surf, (244, 250, 255), (lx, ojo_y), rad_l - 1)
            pygame.draw.rect(surf, COLOR_TINTA, (lx, ojo_y, 2, 2))
            pygame.draw.circle(surf, col_marco, (lx, ojo_y), rad_l, 1)
        pygame.draw.line(surf, col_marco, (ojo_x1 + 2, ojo_y - 1), (ojo_x2 - 2, ojo_y - 1), 1)

    # Cabello
    _dibujar_cabello(surf, cx, y_cabeza, radio_cabeza, dir_x, color_pelo, estilo_pelo, escala, rostro_frontal, factor_ancho)

    # Gorra encima del cabello
    if gorra is not None:
        col_g, col_v = gorra
        rect_g = pygame.Rect(cx - radio_cabeza - 1, y_cabeza - radio_cabeza - 3, radio_cabeza * 2 + 2, radio_cabeza + 3)
        pygame.draw.arc(surf, col_g, rect_g, 0, math.pi, max(5, int(round(7 * escala))))
        pygame.draw.polygon(
            surf,
            col_g,
            [
                (cx - radio_cabeza, y_cabeza - 4),
                (cx + radio_cabeza, y_cabeza - 4),
                (cx + radio_cabeza - 3, y_cabeza - radio_cabeza - 2),
                (cx - radio_cabeza + 3, y_cabeza - radio_cabeza - 2),
            ],
        )
        pygame.draw.polygon(
            surf,
            COLOR_TINTA,
            [
                (cx - radio_cabeza, y_cabeza - 4),
                (cx + radio_cabeza, y_cabeza - 4),
                (cx + radio_cabeza - 3, y_cabeza - radio_cabeza - 2),
                (cx - radio_cabeza + 3, y_cabeza - radio_cabeza - 2),
            ],
            1,
        )
        # Visera apuntando hacia dir_x
        vis_x = cx if dir_x > 0 else cx - int(round(15 * escala))
        vis = pygame.Rect(vis_x, y_cabeza - 6, int(round(15 * escala)), 4)
        pygame.draw.rect(surf, col_v, vis, border_radius=2)
        pygame.draw.rect(surf, COLOR_TINTA, vis, 1, border_radius=2)


def _dibujar_cabello(surf, cx, cy, r, dir_x, color, estilo, escala, rostro_frontal=False, factor_ancho=1.0):
    if estilo == "calvo_lados":
        # Cabello canoso solo a los costados/nuca
        pygame.draw.circle(surf, color, (cx - dir_x * (r - 2), cy - 2), max(3, int(round(4 * escala))))
        pygame.draw.circle(surf, COLOR_TINTA, (cx - dir_x * (r - 2), cy - 2), max(3, int(round(4 * escala))), 1)
        return

    if estilo == "corto":
        pts = [
            (cx - r, cy - 2),
            (cx - r + 2, cy - r - 2),
            (cx + dir_x * 2, cy - r - 3),
            (cx + r - 1, cy - r + 1),
            (cx + r, cy - 3),
            (cx + dir_x * 4, cy - 5),
            (cx - dir_x * 4, cy - 3),
        ]
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, COLOR_TINTA, pts, 1)
    elif estilo == "despeinado":
        pts = [
            (cx - r - 1, cy),
            (cx - r, cy - r),
            (cx - 4, cy - r - 4),
            (cx + 2, cy - r - 2),
            (cx + r + 1, cy - r),
            (cx + r, cy - 2),
            (cx + dir_x * 5, cy - 6),
            (cx - dir_x * 4, cy - 3),
        ]
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, COLOR_TINTA, pts, 1)
    elif estilo == "flequillo":
        # Media melena con caída lateral
        pts = [
            (cx - dir_x * r, cy + 4),
            (cx - r, cy - r + 1),
            (cx, cy - r - 2),
            (cx + r, cy - r + 2),
            (cx + dir_x * r, cy - 3),
            (cx + dir_x * 3, cy - 5),
            (cx - dir_x * 4, cy - 2),
        ]
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, COLOR_TINTA, pts, 1)
    elif estilo == "melena_lacia":
        if rostro_frontal:
            # Frente despejada con raya lateral curva + cabello lacio hasta la altura de mandíbula/cuello
            largo_lado = int(round(6 * escala))
            contorno_cabello = [
                (cx - r - 2, cy + largo_lado),
                (cx - r - 2, cy - 3),
                (cx - r + 1, cy - r + 1),
                (cx - 2, cy - r - 3),
                (cx + 4, cy - r - 2),
                (cx + r - 1, cy - r + 2),
                (cx + r + 2, cy - 2),
                (cx + r + 2, cy + largo_lado),
                (cx + r - 2, cy + largo_lado),
                (cx + r - 2, cy - 4),
                (cx + 3, cy - r + 2),
                (cx - 3, cy - r + 4),
                (cx - r + 2, cy - 3),
                (cx - r + 2, cy + largo_lado),
            ]
            pygame.draw.polygon(surf, color, contorno_cabello)
            pygame.draw.polygon(surf, COLOR_TINTA, contorno_cabello, 1)
            return

        # Raya lateral arriba y mechón lacio hasta el cuello
        x_tras = cx - dir_x * (r + 1)
        x_int = cx - dir_x * 2
        largo_perfil = int(round(7 * escala))
        mechon = [
            (x_tras, cy + largo_perfil),
            (x_tras, cy - r + 2),
            (cx, cy - r - 3),
            (cx + dir_x * (r - 1), cy - r + 1),
            (cx + dir_x * r, cy - 3),
            (cx + dir_x * 4, cy - 6),
            (x_int, cy - 3),
            (x_int - dir_x * int(round(4 * escala)), cy + largo_perfil),
        ]
        pygame.draw.polygon(surf, color, mechon)
        pygame.draw.polygon(surf, COLOR_TINTA, mechon, 1)
        pygame.draw.line(
            surf,
            (58, 56, 66),
            (cx - dir_x * 5, cy - r + 3),
            (cx - dir_x * 5, cy + int(round(5 * escala))),
            1,
        )
    elif estilo == "coleta":
        # Coleta detrás de la cabeza + flequillo superior
        col_x = cx - dir_x * (r + 3)
        pygame.draw.ellipse(surf, color, (col_x - 4, cy - 4, 8, 12))
        pygame.draw.ellipse(surf, COLOR_TINTA, (col_x - 4, cy - 4, 8, 12), 1)
        pts = [
            (cx - r, cy - 2),
            (cx - r + 2, cy - r - 1),
            (cx + r - 2, cy - r - 1),
            (cx + r, cy - 3),
            (cx, cy - 5),
        ]
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, COLOR_TINTA, pts, 1)
    elif estilo == "copete_alto":
        # Cabello oscuro tupido y alto adaptado al ancho facial
        rx = r - int(round(2 * escala)) if factor_ancho < 0.95 else r
        pts = [
            (cx - rx, cy - 1),
            (cx - rx - 1, cy - r + 1),
            (cx - rx + 2, cy - r - 5),
            (cx, cy - r - 6),
            (cx + rx - 2, cy - r - 5),
            (cx + rx + 1, cy - r + 1),
            (cx + rx, cy - 1),
            (cx + rx - 2, cy - 5),
            (cx + 3, cy - 6),
            (cx - 2, cy - 4),
            (cx - 5, cy - 6),
            (cx - rx + 2, cy - 4),
        ]
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, COLOR_TINTA, pts, 1)
    elif estilo == "rizado":
        for dx, dy in [(-7, -8), (-2, -10), (4, -10), (8, -7), (-9, -3)]:
            px = cx + int(round(dx * escala))
            py = cy + int(round(dy * escala))
            rad = max(3, int(round(4.5 * escala)))
            pygame.draw.circle(surf, color, (px, py), rad)
            pygame.draw.circle(surf, COLOR_TINTA, (px, py), rad, 1)


def _dibujar_accesorio(surf, mano_pos, dir_x, escala, tipo):
    mx, my = mano_pos
    if tipo == "folleto":
        hoja = pygame.Rect(mx - 2, my - 8, int(round(9 * escala)), int(round(12 * escala)))
        pygame.draw.rect(surf, (255, 232, 145), hoja, border_radius=1)
        pygame.draw.rect(surf, COLOR_TINTA, hoja, 1, border_radius=1)
        pygame.draw.line(surf, COLOR_TINTA, (hoja.x + 2, hoja.y + 4), (hoja.right - 2, hoja.y + 4), 1)
        pygame.draw.line(surf, COLOR_TINTA, (hoja.x + 2, hoja.y + 7), (hoja.right - 2, hoja.y + 7), 1)
    elif tipo == "libro":
        libro = pygame.Rect(mx - 4, my - 7, int(round(11 * escala)), int(round(13 * escala)))
        pygame.draw.rect(surf, (130, 52, 42), libro, border_radius=2)
        pygame.draw.rect(surf, (245, 240, 220), (libro.x + 2, libro.y + 2, libro.width - 4, 3))
        pygame.draw.rect(surf, COLOR_TINTA, libro, 1, border_radius=2)
    elif tipo == "carpeta":
        carp = pygame.Rect(mx - 3, my - 6, int(round(9 * escala)), int(round(12 * escala)))
        pygame.draw.rect(surf, (80, 50, 110), carp, border_radius=1)
        pygame.draw.rect(surf, COLOR_TINTA, carp, 1, border_radius=1)
    elif tipo == "portapapeles":
        tabla = pygame.Rect(mx - 3, my - 9, int(round(10 * escala)), int(round(13 * escala)))
        pygame.draw.rect(surf, (165, 118, 72), tabla, border_radius=2)
        pygame.draw.rect(surf, (250, 250, 245), (tabla.x + 2, tabla.y + 3, tabla.width - 4, tabla.height - 5))
        pygame.draw.rect(surf, COLOR_TINTA, tabla, 1, border_radius=2)
    elif tipo == "pokeball":
        bx = mx + dir_x * 4
        by = my - 2
        r = max(6, int(round(8 * escala)))
        s_ball = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s_ball, (220, 45, 45), (r + 1, r + 1), r)
        pygame.draw.rect(s_ball, (255, 255, 255), (1, r + 1, r * 2, r))
        # Recorte circular limpio para la mitad inferior blanca
        mask = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (r + 1, r + 1), r)
        s_ball.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        surf.blit(s_ball, (bx - r - 1, by - r - 1))
        pygame.draw.line(surf, COLOR_TINTA, (bx - r + 1, by), (bx + r - 1, by), 2)
        pygame.draw.circle(surf, (255, 255, 255), (bx, by), 3)
        pygame.draw.circle(surf, COLOR_TINTA, (bx, by), 3, 1)
        pygame.draw.circle(surf, COLOR_TINTA, (bx, by), r, 2)
