"""Plano de las piezas sobre la hoja. Solo biblioteca estándar."""

from despiece import (
    HOJA_ANCHO,
    HOJA_LARGO,
    REFILO_HOJA,
    SIERRA_HOJA,
    cortes_lavavajillas,
    calcular_lavavajillas,
    texto_cm,
)
from pdf_lava import _armar
from pdf_zoclo import ALTO, ANCHO, COTA, GUIA, LINEA, MARGEN, HojaPdf, _ancho

TABLERO = (1, 1, 1)
PLACA = (0.93, 0.92, 0.90)
CANTO = (0.11, 0.30, 0.62)
RAYA = (0.72, 0.70, 0.66)
NOMBRE = {
    "Lateral": "Lateral",
    "Techo hueco": "Techo hueco",
    "Techo arriba": "Techo arriba",
    "Entrepaño": "Entrepaño",
    "Tabla": "Tabla",
}
NUMERO = {
    "Lateral": "1",
    "Techo hueco": "2",
    "Techo arriba": "3",
    "Entrepaño": "4",
}


def _nombre(pieza: dict) -> str:
    return NOMBRE.get(pieza["nombre"], pieza["nombre"])


def _punteado(pdf: HojaPdf, x: float, y: float, w: float, h: float) -> None:
    pdf._color(CANTO, True)
    pdf.ops.append("[1.4 1.5] 0 d")
    pdf.ops.append("1.15 w")
    pdf.ops.append(f"{x:.2f} {y:.2f} {w:.2f} {h:.2f} re S")
    pdf.ops.append("[] 0 d")


def _rayado(pdf: HojaPdf, x: float, y: float, w: float, h: float) -> None:
    if w < 6 or h < 6:
        return
    pdf._color(RAYA, True)
    pdf.ops.append("0.45 w")
    paso = 5.5
    inicio = int((y - (x + w)) / paso) - 1
    fin = int(((y + h) - x) / paso) + 2
    for i in range(inicio, fin):
        c = i * paso
        puntos = []
        for borde, fijo in (("v", x), ("v", x + w), ("h", y), ("h", y + h)):
            if borde == "v":
                px, py = fijo, fijo + c
            else:
                py, px = fijo, fijo - c
            if x - 0.1 <= px <= x + w + 0.1 and y - 0.1 <= py <= y + h + 0.1:
                puntos.append((px, py))
        if len(puntos) >= 2:
            a, b = puntos[0], puntos[-1]
            pdf.ops.append(f"{a[0]:.2f} {a[1]:.2f} m {b[0]:.2f} {b[1]:.2f} l S")


def _pagina(numero: int, hojas: list[list[dict]], color: str, grueso: str, respaldo: str) -> HojaPdf:
    pdf = HojaPdf()
    util_l = HOJA_LARGO - REFILO_HOJA
    util_a = HOJA_ANCHO - REFILO_HOJA
    y = ALTO - 48
    pdf.texto(MARGEN, y, f"HOJA {numero}", 20, "F2")
    y -= 18
    pdf.texto(MARGEN, y, f"{color}. Tablero de {grueso} cm.", 12, "F1")
    y -= 15
    pdf.texto(
        MARGEN,
        y,
        f"1 de {texto_cm(HOJA_LARGO)} x {texto_cm(HOJA_ANCHO)} cm. Placa entera.",
        12,
        "F2",
    )
    ancho_px = ANCHO - 2 * MARGEN - 36
    escala = ancho_px / util_l
    alto_px = util_a * escala
    ox = MARGEN
    oy = y - 28 - alto_px
    pdf.rect(ox, oy, ancho_px, alto_px, PLACA, LINEA, 1.1)
    piezas = hojas[numero - 1]
    fila = [pieza for pieza in piezas if pieza["y"] == 0 and not str(pieza["nombre"]).startswith("Lateral")]
    if fila:
        fin = max(pieza["x"] + pieza["w"] for pieza in fila)
        alto_fila = max(pieza["h"] for pieza in fila)
        if util_l - fin > 20:
            _rayado(pdf, ox + fin * escala, oy, (util_l - fin) * escala, alto_fila * escala)
    for pieza in piezas:
        x = ox + pieza["x"] * escala
        y0 = oy + pieza["y"] * escala
        w = pieza["w"] * escala
        h = pieza["h"] * escala
        pdf.rect(x, y0, w, h, TABLERO, None)
        _punteado(pdf, x, y0, w, h)
        nombre = _nombre(pieza)
        marca = NUMERO.get(pieza["nombre"], "")
        if marca and w > 16 and h > 14:
            pdf.texto(x + 3, y0 + h - 11, f"({marca})", 8, "F1", CANTO)
        if w > _ancho(nombre, 9, "F2") + 8 and h > 22:
            pdf.texto_centro(x + w / 2, y0 + h / 2 - 2, nombre, 9, "F2")
        base = texto_cm(pieza["w"])
        lado = texto_cm(pieza["h"])
        if w > _ancho(base, 8, "F2") + 6 and h > 16:
            pdf.texto_centro(x + w / 2, y0 + 4, base, 8, "F2")
        if h > 24:
            pdf.texto(x + w - _ancho(lado, 8, "F2") - 3, y0 + h / 2 - 3, lado, 8, "F2")
    pdf.texto_centro(
        ox + ancho_px / 2,
        oy - 14,
        f"{texto_cm(HOJA_LARGO)} - {texto_cm(REFILO_HOJA)} = {texto_cm(util_l)}",
        10,
        "F2",
        COTA,
    )
    pdf.texto(
        ox + ancho_px + 6,
        oy + alto_px / 2 - 8,
        f"{texto_cm(HOJA_ANCHO)} - {texto_cm(REFILO_HOJA)} = {texto_cm(util_a)}",
        8,
        "F2",
        COTA,
    )
    y = oy - 32
    pdf.texto(MARGEN, y, "En esta hoja", 12, "F2")
    y -= 15
    for pieza in piezas:
        linea = f"({NUMERO.get(pieza['nombre'], '-')})  {_nombre(pieza)}   {texto_cm(pieza['w'])} x {texto_cm(pieza['h'])} cm"
        pdf.texto(MARGEN, y, linea, 11, "F1")
        y -= 14
    y -= 2
    pdf.texto(MARGEN, y, f"Entre corte y corte, {texto_cm(SIERRA_HOJA)} cm de sierra.", 11, "F1", GUIA)
    y -= 14
    pdf.texto(MARGEN, y, "El canto de 0.45 mm va en los cuatro lados.", 11, "F1", GUIA)
    y -= 14
    pdf.texto(MARGEN, y, "La veta va a lo largo. Las piezas no se giran.", 11, "F1", GUIA)
    if numero == len(hojas):
        y -= 14
        pdf.texto(MARGEN, y, "La placa entra entera. El refilo es de 1 cm.", 11, "F1")
        if respaldo:
            y -= 14
            pdf.texto(MARGEN, y, respaldo, 11, "F1")
    return pdf


def pdf_corte(datos: dict) -> bytes | None:
    resultado = calcular_lavavajillas(datos)
    if not resultado.listo:
        return None
    hojas = cortes_lavavajillas(resultado.piezas)
    if not hojas:
        return None
    color = str(datos.get("color") or "Arauco Melamina - Turmalina - MDF").strip() or "Arauco Melamina - Turmalina - MDF"
    grueso = texto_cm(resultado.esquema["espesor"])
    respaldo = ""
    for pieza in resultado.piezas:
        if pieza.nombre.startswith("Respaldo"):
            respaldo = (
                f"El respaldo, {texto_cm(pieza.alto)} x {texto_cm(pieza.ancho)} cm, "
                f"es de {texto_cm(pieza.espesor)} cm. Va en otra hoja."
            )
    paginas = [_pagina(i, hojas, color, grueso, respaldo) for i in range(1, len(hojas) + 1)]
    return _armar(paginas, "Corte")
