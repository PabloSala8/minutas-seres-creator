from io import BytesIO
from pathlib import Path
from copy import deepcopy
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn
import copy

from utils import (
    numero_a_letras, formatear_numero,
    formatear_fecha_evento, formatear_fecha_simple
)

TEMPLATES_DIR = Path(__file__).parent / "templates"


# ---------------------------------------------------------------------------
# Helpers para manipular párrafos / runs
# ---------------------------------------------------------------------------

def _get_full_text(paragraph) -> str:
    return "".join(run.text for run in paragraph.runs)


def _replace_marker_in_paragraph(paragraph, marker: str, value: str):
    """Reemplaza 'marker' por 'value' en los runs de un párrafo (sin negrilla).
    Usado internamente por helpers que no requieren bold."""
    full = _get_full_text(paragraph)
    if marker not in full:
        return False
    if not paragraph.runs:
        return False
    base = paragraph.runs[0]
    fmt = {
        "bold": base.bold, "italic": base.italic, "underline": base.underline,
        "font_name": base.font.name, "font_size": base.font.size,
    }
    new_text = full.replace(marker, value)
    for run in paragraph.runs:
        run.text = ""
    paragraph.runs[0].text = new_text
    r = paragraph.runs[0]
    r.bold = fmt["bold"]; r.italic = fmt["italic"]; r.underline = fmt["underline"]
    r.font.name = fmt["font_name"]; r.font.size = fmt["font_size"]
    return True


def _apply_all_replacements_bold(paragraph, reemplazos: dict):
    """
    Reemplaza todos los marcadores del dict en UNA sola pasada.
    Los valores quedan en negrilla; el texto fijo sin negrilla.
    Así se evita que reemplazos sucesivos borren la negrilla anterior.
    """
    full = _get_full_text(paragraph)
    if not any(m in full for m in reemplazos):
        return
    if not paragraph.runs:
        return

    # Construir lista de (texto, bold) recorriendo el string de izquierda a derecha
    segments = []
    remaining = full
    while remaining:
        first_pos = len(remaining)
        first_marker = None
        for marker in reemplazos:
            pos = remaining.find(marker)
            if pos != -1 and pos < first_pos:
                first_pos = pos
                first_marker = marker
        if first_marker is None:
            segments.append((remaining, False))
            break
        if first_pos > 0:
            segments.append((remaining[:first_pos], False))
        segments.append((reemplazos[first_marker], True))
        remaining = remaining[first_pos + len(first_marker):]

    base = paragraph.runs[0]
    fmt = {
        "italic": base.italic, "underline": base.underline,
        "font_name": base.font.name, "font_size": base.font.size,
    }
    for run in paragraph.runs:
        run.text = ""

    first = True
    for text, bold in segments:
        if not text:
            continue
        if first and paragraph.runs:
            r = paragraph.runs[0]
            first = False
        else:
            r = paragraph.add_run("")
        r.text = text
        r.bold = bold
        r.italic = fmt["italic"]
        r.underline = fmt["underline"]
        r.font.name = fmt["font_name"]
        r.font.size = fmt["font_size"]


def _iter_all_paragraphs(doc):
    """Itera todos los párrafos del documento incluidos los de tablas."""
    for para in doc.paragraphs:
        yield para
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    yield para


def _remove_paragraph(paragraph):
    """Elimina un párrafo del documento."""
    p = paragraph._element
    p.getparent().remove(p)


# ---------------------------------------------------------------------------
# Procesamiento de bloques condicionales (párrafos separados)
# ---------------------------------------------------------------------------

def _process_block_conditional(doc, inicio_marker: str, fin_marker: str, keep: bool):
    """
    Procesa un bloque condicional.
    - Si ambos marcadores están en el MISMO párrafo (inline): elimina marcadores o fragmento.
    - Si están en párrafos separados: elimina párrafos marcadores o bloque completo.
    Si keep=True: conserva el contenido entre marcadores (solo elimina los marcadores).
    Si keep=False: elimina todo incluyendo el contenido entre marcadores.
    """
    paragraphs = list(_iter_all_paragraphs(doc))
    inside = False
    to_remove = []

    for para in paragraphs:
        text = _get_full_text(para)

        # Ambos marcadores en el MISMO párrafo → manejo inline
        if inicio_marker in text and fin_marker in text:
            if keep:
                new_text = text.replace(inicio_marker, "").replace(fin_marker, "")
            else:
                # Eliminar TODOS los pares (puede haber varios en el mismo párrafo)
                new_text = text
                while inicio_marker in new_text and fin_marker in new_text:
                    start = new_text.find(inicio_marker)
                    end = new_text.find(fin_marker) + len(fin_marker)
                    new_text = new_text[:start] + new_text[end:]
            _rewrite_paragraph_text(para, new_text)
            continue

        if inicio_marker in text:
            inside = True
            if keep:
                # Solo eliminar el marcador, conservar el resto del párrafo
                _rewrite_paragraph_text(para, text.replace(inicio_marker, ""))
            else:
                # Conservar texto antes del marcador; eliminar el marcador y lo que sigue
                before = text[:text.find(inicio_marker)]
                if before.strip():
                    _rewrite_paragraph_text(para, before)
                else:
                    to_remove.append(para)
            continue
        if fin_marker in text:
            inside = False
            if keep:
                # Solo eliminar el marcador, conservar el resto del párrafo
                _rewrite_paragraph_text(para, text.replace(fin_marker, ""))
            else:
                # Conservar texto después del marcador; eliminar el marcador y lo que precede
                after = text[text.find(fin_marker) + len(fin_marker):]
                if after.strip():
                    _rewrite_paragraph_text(para, after)
                else:
                    to_remove.append(para)
            continue
        if inside and not keep:
            to_remove.append(para)

    for para in to_remove:
        _remove_paragraph(para)


def _rewrite_paragraph_text(para, new_text: str):
    """Reescribe el texto de un párrafo en el primer run, preservando su formato."""
    if not para.runs:
        return
    fmt = {
        "bold": para.runs[0].bold,
        "italic": para.runs[0].italic,
        "underline": para.runs[0].underline,
        "font_name": para.runs[0].font.name,
        "font_size": para.runs[0].font.size,
    }
    for run in para.runs:
        run.text = ""
    para.runs[0].text = new_text
    para.runs[0].bold = fmt["bold"]
    para.runs[0].italic = fmt["italic"]
    para.runs[0].underline = fmt["underline"]
    para.runs[0].font.name = fmt["font_name"]
    para.runs[0].font.size = fmt["font_size"]


# ---------------------------------------------------------------------------
# Procesamiento de condicional inline {{INICIO_CON_MARCA}} / {{FIN_CON_MARCA}}
# ---------------------------------------------------------------------------

def _process_inline_conditional(doc, tiene_marca: bool):
    """
    Procesa el bloque inline {{INICIO_CON_MARCA}}...{{FIN_CON_MARCA}} dentro de un párrafo.
    Si tiene_marca=True: elimina solo los marcadores, conserva el texto entre ellos.
    Si tiene_marca=False: elimina los marcadores y todo el texto entre ellos.
    """
    INICIO = "{{INICIO_CON_MARCA}}"
    FIN = "{{FIN_CON_MARCA}}"

    for para in _iter_all_paragraphs(doc):
        full = _get_full_text(para)
        if INICIO not in full:
            continue

        if tiene_marca:
            # Eliminar solo los marcadores
            new_text = full.replace(INICIO, "").replace(FIN, "")
        else:
            # Eliminar todo desde INICIO hasta FIN inclusive
            start = full.find(INICIO)
            end = full.find(FIN)
            if start != -1 and end != -1:
                new_text = full[:start] + full[end + len(FIN):]
            else:
                new_text = full.replace(INICIO, "").replace(FIN, "")

        # Reescribir el párrafo
        if para.runs:
            fmt = {
                "bold": para.runs[0].bold,
                "italic": para.runs[0].italic,
                "underline": para.runs[0].underline,
                "font_name": para.runs[0].font.name,
                "font_size": para.runs[0].font.size,
            }
            for run in para.runs:
                run.text = ""
            para.runs[0].text = new_text
            para.runs[0].bold = fmt["bold"]
            para.runs[0].italic = fmt["italic"]
            para.runs[0].underline = fmt["underline"]
            para.runs[0].font.name = fmt["font_name"]
            para.runs[0].font.size = fmt["font_size"]


# ---------------------------------------------------------------------------
# Construcción de Bloque A
# ---------------------------------------------------------------------------

def _build_bloque_a(datos: dict) -> list:
    """
    Retorna lista de segmentos (texto, bold) para el Bloque A.
    """
    fecha_evento_texto = formatear_fecha_evento(datos["fecha_evento"])
    hora_entrega = datos["hora_entrega"]
    items = datos["items_bloque_a"]

    segmentos = []

    # Intro fija
    segmentos.append((
        f"Entregar en las instalaciones de la Universidad EAFIT a Juanita Laverde Cardona "
        f"con cédula de ciudadanía 1034988857 hasta el {fecha_evento_texto} a las {hora_entrega}",
        False
    ))

    total = 0
    for i, item in enumerate(items):
        tipo = item["tipo"]
        desc = item["descripcion"]
        valor_unit = int(item["valor_unitario"])

        segmentos.append((", ", False))

        if tipo == "Servicio":
            total += valor_unit
            segmentos.append((f"{desc} por un valor de ", False))
            segmentos.append((formatear_numero(valor_unit), True))
            segmentos.append((" (", False))
            segmentos.append((numero_a_letras(valor_unit), True))
            segmentos.append((")", False))
        else:  # Producto
            cantidad = int(item["cantidad"])
            subtotal = cantidad * valor_unit
            total += subtotal
            from num2words import num2words
            cantidad_letras = num2words(cantidad, lang="es")
            segmentos.append((f"la cantidad de {cantidad} ({cantidad_letras}) {desc} por un valor unitario de ", False))
            segmentos.append((formatear_numero(valor_unit), True))
            segmentos.append((" (", False))
            segmentos.append((numero_a_letras(valor_unit), True))
            segmentos.append((") por un valor de ", False))
            segmentos.append((formatear_numero(subtotal), True))
            segmentos.append((" (", False))
            segmentos.append((numero_a_letras(subtotal), True))
            segmentos.append((")", False))

    # Total final
    segmentos.append((", para un valor total de ", False))
    segmentos.append((formatear_numero(total), True))
    segmentos.append((" (", False))
    segmentos.append((numero_a_letras(total), True))
    segmentos.append((").", False))

    return segmentos


# ---------------------------------------------------------------------------
# Construcción de Bloque B
# ---------------------------------------------------------------------------

def _build_bloque_b(datos: dict, precios: list) -> list:
    """
    Retorna lista de segmentos (texto, bold) para el Bloque B.
    """
    items_b = datos["items_bloque_b"]  # lista de dicts con id, cantidad/m2/dias
    fecha_ini = formatear_fecha_simple(datos["fecha_pub_inicio"])
    fecha_fin = formatear_fecha_simple(datos["fecha_pub_fin"])

    # Construir descripción de cada ítem
    from num2words import num2words

    precios_map = {p["id"]: p for p in precios}
    items_desc = []  # lista de (segmentos_lista, subtotal, red)
    total = 0
    tiene_instagram = False
    tiene_tiktok = False

    for item_sel in items_b:
        pid = item_sel["id"]
        precio_info = precios_map[pid]
        segs = []

        if precio_info.get("es_stand"):
            m2 = int(item_sel["m2"])
            dias = int(item_sel["dias"])
            subtotal = 290000 * m2 * dias
            total += subtotal
            dias_str = "día" if dias == 1 else "días"
            segs.append(("1 (uno) Stand de ", False))
            segs.append((f"{m2} m² por {dias} {dias_str} a ", False))
            segs.append((formatear_numero(290000), True))
            segs.append((" (", False))
            segs.append(("DOSCIENTOS NOVENTA MIL PESOS COLOMBIANOS", True))
            segs.append((") por m² por día, por un valor total de ", False))
            segs.append((formatear_numero(subtotal), True))
            segs.append((" (", False))
            segs.append((numero_a_letras(subtotal), True))
            segs.append((")", False))
            items_desc.append((segs, subtotal, None))
        else:
            precios_ig = precio_info.get("precios_ig")
            nombre = precio_info["nombre"]
            red = precio_info.get("red")

            if precios_ig:
                # Una entrada por cuenta con cantidad > 0
                tiene_instagram = True
                for cuenta, precio_unit in [
                    ("principal", precios_ig["principal"]),
                    ("secundaria", precios_ig["secundaria"]),
                ]:
                    qty_key = f"qty_{cuenta}"
                    cantidad = int(item_sel.get(qty_key, 0))
                    if cantidad == 0:
                        continue
                    subtotal = precio_unit * cantidad
                    total += subtotal
                    cantidad_letras = num2words(cantidad, lang="es")
                    handle = "@sereseafit" if cuenta == "principal" else "@sevaleser.eafit"
                    entry_segs = []
                    entry_segs.append((f"{cantidad} ({cantidad_letras}) {nombre} ({handle}) por un valor de ", False))
                    entry_segs.append((formatear_numero(subtotal), True))
                    entry_segs.append((" (", False))
                    entry_segs.append((numero_a_letras(subtotal), True))
                    entry_segs.append((")", False))
                    items_desc.append((entry_segs, subtotal, red))
            else:
                cantidad = int(item_sel["cantidad"])
                precio_unit = precio_info["precio"]
                subtotal = precio_unit * cantidad
                total += subtotal
                cantidad_letras = num2words(cantidad, lang="es")
                if red == "tiktok":
                    tiene_tiktok = True

                segs.append((f"{cantidad} ({cantidad_letras}) {nombre} por un valor de ", False))
                segs.append((formatear_numero(subtotal), True))
                segs.append((" (", False))
                segs.append((numero_a_letras(subtotal), True))
                segs.append((")", False))
                items_desc.append((segs, subtotal, red))

    # Construir frase de redes: recopilar cuentas IG realmente usadas
    ig_cuentas_usadas = set()
    for item_sel in items_b:
        pid_check = item_sel["id"]
        info_check = precios_map[pid_check]
        if info_check.get("red") == "instagram":
            if int(item_sel.get("qty_principal", 0)) > 0:
                ig_cuentas_usadas.add("principal")
            if int(item_sel.get("qty_secundaria", 0)) > 0:
                ig_cuentas_usadas.add("secundaria")

    if "principal" in ig_cuentas_usadas and "secundaria" in ig_cuentas_usadas:
        ig_str = "(@sereseafit y @sevaleser.eafit)"
    elif "secundaria" in ig_cuentas_usadas:
        ig_str = "(@sevaleser.eafit)"
    else:
        ig_str = "(@sereseafit)"

    if tiene_instagram and tiene_tiktok:
        en_redes = f" en el Instagram {ig_str} y TikTok (@gruposeres) de EL ORGANIZADOR"
    elif tiene_instagram:
        en_redes = f" en el Instagram {ig_str} de EL ORGANIZADOR"
    elif tiene_tiktok:
        en_redes = " en el TikTok (@gruposeres) de EL ORGANIZADOR"
    else:
        en_redes = ""

    # Ensamblar segmentos
    segmentos = [("Conceder a EL PATROCINADOR ", False)]

    for i, (segs, subtotal, red) in enumerate(items_desc):
        segmentos.extend(segs)
        if i < len(items_desc) - 1:
            segmentos.append((", " if i < len(items_desc) - 2 else " y ", False))

    segmentos.append((en_redes, False))
    segmentos.append((f" que se publicarán entre el {fecha_ini} y {fecha_fin}, por un valor total de ", False))
    segmentos.append((formatear_numero(total), True))
    segmentos.append((" (", False))
    segmentos.append((numero_a_letras(total), True))
    segmentos.append((").", False))

    return segmentos


# ---------------------------------------------------------------------------
# Reemplazar marcador de bloque con segmentos (bold/no bold)
# ---------------------------------------------------------------------------

def _replace_block_marker(doc, marker: str, segmentos: list):
    """
    Encuentra el párrafo con el marcador y lo reemplaza con los segmentos dados.
    Cada segmento es (texto, bold).
    """
    for para in _iter_all_paragraphs(doc):
        if marker in _get_full_text(para):
            # Guardar propiedades del párrafo (fuente base)
            base_font_name = None
            base_font_size = None
            if para.runs:
                base_font_name = para.runs[0].font.name
                base_font_size = para.runs[0].font.size

            # Limpiar runs existentes
            for run in para.runs:
                run.text = ""

            # Agregar nuevos runs
            first = True
            for texto, bold in segmentos:
                if first and para.runs:
                    run = para.runs[0]
                    run.text = texto
                    run.bold = bold
                    if base_font_name:
                        run.font.name = base_font_name
                    if base_font_size:
                        run.font.size = base_font_size
                    first = False
                else:
                    run = para.add_run(texto)
                    run.bold = bold
                    if base_font_name:
                        run.font.name = base_font_name
                    if base_font_size:
                        run.font.size = base_font_size
            return True
    return False


# ---------------------------------------------------------------------------
# Función principal
# ---------------------------------------------------------------------------

def generar_contrato(datos: dict) -> BytesIO:
    import json

    # Cargar precios
    precios_path = Path(__file__).parent / "precios.json"
    with open(precios_path, encoding="utf-8") as f:
        precios = json.load(f)["items"]

    # Cargar template
    template_path = TEMPLATES_DIR / "canje.docx"
    doc = Document(str(template_path))

    es_juridica = datos["tipo_persona"] == "Persona Jurídica"
    tiene_marca = bool(datos.get("nombre_marca", "").strip())

    # 1. Procesar condicionales de persona
    _process_block_conditional(
        doc,
        "{{INICIO_PERSONA_NATURAL}}", "{{FIN_PERSONA_NATURAL}}",
        keep=(not es_juridica)
    )
    _process_block_conditional(
        doc,
        "{{INICIO_PERSONA_JURIDICA}}", "{{FIN_PERSONA_JURIDICA}}",
        keep=es_juridica
    )

    # 2. Procesar condicional inline de marca
    _process_inline_conditional(doc, tiene_marca)

    # 3. Preparar valores de reemplazo
    nombre_empresa = datos["nombre_empresa"]
    identificacion_label = "NIT" if es_juridica else "cédula de ciudadanía"
    identificacion = datos["identificacion"]
    nombre_rep_legal = datos.get("nombre_rep_legal") or datos.get("nombre_empresa", "")

    # Calcular total bloque A
    total_a = 0
    for item in datos["items_bloque_a"]:
        if item["tipo"] == "Servicio":
            total_a += int(item["valor_unitario"])
        else:
            total_a += int(item["cantidad"]) * int(item["valor_unitario"])

    from utils import formatear_fecha_contrato
    reemplazos = {
        "{{FECHA_CONTRATO}}": formatear_fecha_contrato(datos["fecha_contrato"]),
        "{{NOMBRE_EMPRESA}}": nombre_empresa,
        "{{IDENTIFICACION_LABEL}}": identificacion_label,
        "{{IDENTIFICACION}}": identificacion,
        "{{NOMBRE_EVENTO}}": datos["nombre_evento"],
        "{{FECHA_EVENTO_TEXTO}}": formatear_fecha_evento(datos["fecha_evento"]),
        "{{FECHA_EVENTO_SIMPLE}}": formatear_fecha_simple(datos["fecha_evento"]),
        "{{HORARIO_EVENTO}}": datos["horario_evento"],
        "{{VALOR_TOTAL_PATROCINIO}}": formatear_numero(total_a),
        "{{VALOR_TOTAL_PATROCINIO_LETRAS}}": numero_a_letras(total_a),
        "{{NOMBRE_REP_LEGAL}}": nombre_rep_legal,
        "{{MARCA}}": datos.get("nombre_marca", ""),
    }

    # 4. Reemplazar marcadores simples (todos en una pasada, valores en negrilla)
    for para in _iter_all_paragraphs(doc):
        _apply_all_replacements_bold(para, reemplazos)

    # 5. Reemplazar BLOQUE_A
    segs_a = _build_bloque_a(datos)
    _replace_block_marker(doc, "{{BLOQUE_A}}", segs_a)

    # 6. Reemplazar BLOQUE_B
    segs_b = _build_bloque_b(datos, precios)
    _replace_block_marker(doc, "{{BLOQUE_B}}", segs_b)

    # 7. Guardar en memoria
    output = BytesIO()
    doc.save(output)
    output.seek(0)
    return output


# ---------------------------------------------------------------------------
# Reemplazo inline de un marcador de bloque (preserva texto anterior/posterior)
# ---------------------------------------------------------------------------

def _replace_inline_block_marker(doc, marker: str, segmentos: list):
    """
    Reemplaza 'marker' dentro de un run específico, insertando los segmentos
    en esa posición exacta. Todos los demás runs del párrafo quedan intactos
    (conservando su texto y formato en negrilla).
    """
    for para in _iter_all_paragraphs(doc):
        if marker not in _get_full_text(para):
            continue

        # Encontrar el run exacto que contiene el marcador
        target_run = None
        for run in para.runs:
            if marker in run.text:
                target_run = run
                break

        if target_run is None:
            # Marcador dividido entre runs (no debería ocurrir) — fallback
            _replace_block_marker(doc, marker, segmentos)
            return True

        text_before = target_run.text[:target_run.text.find(marker)]
        text_after = target_run.text[target_run.text.find(marker) + len(marker):]
        base_font_name = target_run.font.name
        base_font_size = target_run.font.size

        # Modificar el run original para que contenga solo el texto anterior
        target_run.text = text_before
        target_run.bold = False

        # Insertar los nuevos runs justo después del run original, en orden
        ref_elem = target_run._element
        to_insert = list(segmentos) + ([(text_after, False)] if text_after else [])

        for texto, bold in to_insert:
            if not texto:
                continue
            new_run = para.add_run("")
            new_run.text = texto
            new_run.bold = bold
            if base_font_name:
                new_run.font.name = base_font_name
            if base_font_size:
                new_run.font.size = base_font_size
            # Mover el run a la posición correcta (justo después de ref_elem)
            new_run._element.getparent().remove(new_run._element)
            ref_elem.addnext(new_run._element)
            ref_elem = new_run._element

        return True
    return False


# ---------------------------------------------------------------------------
# Construcción de Bloque Productos (Obsequio)
# ---------------------------------------------------------------------------

def _build_bloque_productos(datos: dict) -> list:
    """
    Retorna lista de segmentos (texto, bold) para el bloque de productos del Obsequio.
    Sin intro fija ni total al final (el total va como marker separado).
    """
    from num2words import num2words
    items = datos["items_productos"]
    segmentos = []

    for i, item in enumerate(items):
        tipo = item["tipo"]
        desc = item["descripcion"]
        valor_unit = int(item["valor_unitario"])

        if i > 0:
            segmentos.append((", ", False))

        if tipo == "Servicio":
            segmentos.append((f"{desc} por un valor de ", False))
            segmentos.append((formatear_numero(valor_unit), True))
            segmentos.append((" (", False))
            segmentos.append((numero_a_letras(valor_unit), True))
            segmentos.append((")", False))
        else:  # Producto
            cantidad = int(item["cantidad"])
            subtotal = cantidad * valor_unit
            cantidad_letras = num2words(cantidad, lang="es")
            segmentos.append((f"la cantidad de {cantidad} ({cantidad_letras}) {desc} por un valor unitario de ", False))
            segmentos.append((formatear_numero(valor_unit), True))
            segmentos.append((" (", False))
            segmentos.append((numero_a_letras(valor_unit), True))
            segmentos.append((") por un valor de ", False))
            segmentos.append((formatear_numero(subtotal), True))
            segmentos.append((" (", False))
            segmentos.append((numero_a_letras(subtotal), True))
            segmentos.append((")", False))

    return segmentos


# ---------------------------------------------------------------------------
# Generación contrato Obsequio
# ---------------------------------------------------------------------------

def generar_contrato_obsequio(datos: dict) -> BytesIO:
    from utils import formatear_fecha_contrato

    template_path = TEMPLATES_DIR / "obsequio.docx"
    doc = Document(str(template_path))

    es_juridica = datos["tipo_persona"] == "Persona Jurídica"

    # 1. Procesar condicionales de persona
    _process_block_conditional(
        doc,
        "{{INICIO_PERSONA_NATURAL}}", "{{FIN_PERSONA_NATURAL}}",
        keep=(not es_juridica)
    )
    _process_block_conditional(
        doc,
        "{{INICIO_PERSONA_JURIDICA}}", "{{FIN_PERSONA_JURIDICA}}",
        keep=es_juridica
    )

    # 2. Calcular total
    total = 0
    for item in datos["items_productos"]:
        if item["tipo"] == "Servicio":
            total += int(item["valor_unitario"])
        else:
            total += int(item["cantidad"]) * int(item["valor_unitario"])

    # 3. Replacements simples con negrilla (ANTES de insertar BLOQUE_PRODUCTOS)
    reemplazos = {
        "{{FECHA_CONTRATO}}": formatear_fecha_contrato(datos["fecha_contrato"]),
        "{{NOMBRE_REP_LEGAL}}": datos.get("nombre_rep_legal", ""),
        "{{NOMBRE_EMPRESA}}": datos["nombre_empresa"],
        "{{CEDULA_REP_LEGAL}}": datos.get("cedula_rep_legal", ""),
        "{{IDENTIFICACION}}": datos["identificacion"],
        "{{CIUDAD}}": datos["ciudad"],
        "{{CIUDAD_EXPEDICION_CEDULA}}": datos["ciudad_expedicion_cedula"],
        "{{VALOR_TOTAL}}": formatear_numero(total),
        "{{VALOR_TOTAL_LETRAS}}": numero_a_letras(total),
    }

    for para in _iter_all_paragraphs(doc):
        _apply_all_replacements_bold(para, reemplazos)

    # 4. Reemplazar BLOQUE_PRODUCTOS inline a nivel de run (preserva negrilla del resto)
    segs = _build_bloque_productos(datos)
    _replace_inline_block_marker(doc, "{{BLOQUE_PRODUCTOS}}", segs)

    output = BytesIO()
    doc.save(output)
    output.seek(0)
    return output


# ---------------------------------------------------------------------------
# Generación contratos Ponente (carta + autorización)
# ---------------------------------------------------------------------------

def generar_contratos_ponente(datos: dict):
    """Genera los dos documentos del ponente y retorna (carta_bytes, aut_bytes)."""
    from utils import formatear_fecha_contrato, formatear_fecha_simple

    # --- Carta al ponente (ponente.docx) ---
    doc_carta = Document(str(TEMPLATES_DIR / "ponente.docx"))
    reemplazos_carta = {
        "{{FECHA DEL CONTRATO}}": formatear_fecha_contrato(datos["fecha_contrato"]),
        "{{NOMBRE PERSONA}}": datos["nombre_ponente"],
        "{{NOMBRE DEL EVENTO}}": datos["nombre_evento"],
        "{{FECHA DEL EVENTO}}": formatear_fecha_simple(datos["fecha_evento"]),
        "{{CARGO DEL PONENTE}}": datos["cargo_ponente"],
        "{{FECHA DE LA PONENCIA}}": formatear_fecha_simple(datos["fecha_ponencia"]),
        "{{HORARIO DE LA CHARLA}}": datos["horario_charla"],
        "{{NOMBRE DE LA PONENCIA}}": datos["nombre_ponencia"],
        "{{MODALIDAD DE LA PONENCIA}}": datos["modalidad_ponencia"],
        "{{LUGAR ESPECÍFICO DE LA PONENCIA}}": datos["lugar_ponencia"],
        "{{DURACIÓN DE LA PONENCIA}}": datos["duracion_ponencia"],
        "{{PERFIL DE ASISTENTES}}": datos["perfil_asistentes"],
        "{{APOYOS AUDIOVISUALES}}": datos["apoyos_audiovisuales"],
        "{{AUDIENCIA ESTIMADA}}": datos["audiencia_estimada"],
    }
    for para in _iter_all_paragraphs(doc_carta):
        _apply_all_replacements_bold(para, reemplazos_carta)
    out_carta = BytesIO()
    doc_carta.save(out_carta)
    out_carta.seek(0)

    # --- Autorización de marca (ponente_aut.docx) ---
    doc_aut = Document(str(TEMPLATES_DIR / "ponente_aut.docx"))
    reemplazos_aut = {
        "{{FECHA DEL CONTRATO}}": formatear_fecha_contrato(datos["fecha_contrato"]),
        "{{NOMBRE DE LA PERSONA}}": datos["nombre_ponente"],
        "{{IDENTIFICACIÓN}}": datos["tipo_id_ponente"],
        "{{NUMERO DE IDENTIFICACIÓN}}": datos["numero_id_ponente"],
        "{{NOMBRE DEL EVENTO}}": datos["nombre_evento"],
        "{{FECHA DEL EVENTO}}": formatear_fecha_simple(datos["fecha_evento"]),
    }
    for para in _iter_all_paragraphs(doc_aut):
        _apply_all_replacements_bold(para, reemplazos_aut)
    out_aut = BytesIO()
    doc_aut.save(out_aut)
    out_aut.seek(0)

    return out_carta, out_aut


# ---------------------------------------------------------------------------
# Crear placeholders para los otros templates
# ---------------------------------------------------------------------------

def crear_placeholders():
    """Crea archivos Word placeholder para los tipos de contrato no implementados."""
    tipos = {
        "donacion.docx": "DONACIÓN",
        "patrocinio_dinero.docx": "PATROCINIO POR DINERO",
    }
    for filename, nombre in tipos.items():
        path = TEMPLATES_DIR / filename
        if not path.exists():
            doc = Document()
            doc.add_paragraph(f"TEMPLATE PENDIENTE - {nombre}")
            doc.save(str(path))
