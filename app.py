import json
import datetime
from pathlib import Path

import streamlit as st

# ---------------------------------------------------------------------------
# Configuración de página
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Generador de Contratos - Seres EAFIT", layout="centered")

# ---------------------------------------------------------------------------
# CSS personalizado
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    /* Colores base */
    :root {
        --primary: #1B3A6B;
        --accent: #4AADBE;
    }

    /* Encabezados */
    h1, h2, h3 { color: #1B3A6B; }

    /* Botón principal */
    div.stButton > button[kind="primary"],
    div.stDownloadButton > button {
        background-color: #1B3A6B !important;
        color: white !important;
        border: none !important;
        padding: 0.6rem 1.4rem;
        font-size: 1rem;
        border-radius: 6px;
        font-weight: 600;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stDownloadButton > button:hover {
        background-color: #4AADBE !important;
    }

    /* Separador de sección */
    .section-title {
        color: #1B3A6B;
        font-weight: 700;
        font-size: 1.1rem;
        border-bottom: 2px solid #4AADBE;
        padding-bottom: 4px;
        margin-top: 1.5rem;
        margin-bottom: 0.8rem;
    }

    /* Contenedor de ítem bloque A */
    .item-container {
        border: 1px solid #d0d8e8;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
        background: #f8fafd;
    }

    /* Total destacado */
    .total-box {
        background: #1B3A6B;
        color: white;
        padding: 8px 16px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 1rem;
        display: inline-block;
        margin-top: 8px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Inicialización de session_state
# ---------------------------------------------------------------------------
if "items_bloque_a" not in st.session_state:
    st.session_state["items_bloque_a"] = []
if "items_obsequio" not in st.session_state:
    st.session_state["items_obsequio"] = []

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
logo_path = Path(__file__).parent / "assets" / "LOGO SERES.jpeg"
col_logo, col_title = st.columns([1, 4])
with col_logo:
    if logo_path.exists():
        st.image(str(logo_path), width=90)
with col_title:
    st.markdown("## Generador de Contratos")
    st.markdown("**Seres EAFIT** · Ser eafitense solidario")

st.markdown("---")

# ---------------------------------------------------------------------------
# Cargar precios
# ---------------------------------------------------------------------------
precios_path = Path(__file__).parent / "precios.json"
with open(precios_path, encoding="utf-8") as f:
    precios_data = json.load(f)["items"]

# ---------------------------------------------------------------------------
# SECCIÓN 1 – INFORMACIÓN BÁSICA
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">1. Información básica</div>', unsafe_allow_html=True)

tipo_contrato = st.selectbox(
    "Tipo de contrato",
    ["Canje", "Obsequio", "Ponente"]
)


fecha_contrato = st.date_input("Fecha del contrato", value=datetime.date.today())

# ---------------------------------------------------------------------------
# Variables Ponente (inicializar para evitar NameError en otras ramas)
# ---------------------------------------------------------------------------
nombre_ponente = ""
tipo_id_ponente = "cédula de ciudadanía"
numero_id_ponente = ""
nombre_evento_ponente = ""
fecha_evento_ponente = datetime.date.today()
cargo_ponente = ""
nombre_ponencia = ""
fecha_ponencia = datetime.date.today()
horario_charla = ""
modalidad_ponencia = "Presencial"
lugar_ponencia = ""
duracion_ponencia = ""
perfil_asistentes = ""
apoyos_audiovisuales = ""
audiencia_estimada = 1

# ---------------------------------------------------------------------------
# SECCIÓN 2 – DATOS DEL PATROCINADOR / DONANTE / PONENTE
# ---------------------------------------------------------------------------
if tipo_contrato == "Ponente":
    st.markdown('<div class="section-title">2. Datos del ponente</div>', unsafe_allow_html=True)

    nombre_ponente = st.text_input("Nombre completo del ponente *")
    col_tid, col_nid = st.columns(2)
    with col_tid:
        tipo_id_ponente = st.selectbox(
            "Tipo de identificación",
            ["cédula de ciudadanía", "cédula de extranjería", "pasaporte"]
        )
    with col_nid:
        numero_id_ponente = st.text_input("Número de identificación *")

else:
    tipo_persona = st.radio("Tipo de persona", ["Persona Jurídica", "Persona Natural"])

    seccion2_titulo = "2. Datos del donante" if tipo_contrato == "Obsequio" else "2. Datos del patrocinador"
    st.markdown(f'<div class="section-title">{seccion2_titulo}</div>', unsafe_allow_html=True)

    nombre_empresa = ""
    identificacion = ""
    nombre_rep_legal = ""
    nombre_marca = ""
    cedula_rep_legal = ""
    ciudad = ""
    ciudad_expedicion_cedula = ""

    if tipo_persona == "Persona Jurídica":
        nombre_empresa = st.text_input("Nombre de la empresa *")
        identificacion = st.text_input("NIT *")
        nombre_rep_legal = st.text_input("Nombre del representante legal *")
        if tipo_contrato == "Obsequio":
            cedula_rep_legal = st.text_input("Cédula del representante legal *")
        else:
            tiene_marca = st.checkbox("¿La empresa tiene una marca diferente a su nombre?")
            if tiene_marca:
                nombre_marca = st.text_input("Nombre de la marca")
    else:
        nombre_empresa = st.text_input("Nombre completo *")
        identificacion = st.text_input("Cédula de ciudadanía *")
        nombre_rep_legal = nombre_empresa
        if tipo_contrato != "Obsequio":
            tiene_marca = st.checkbox("¿Representa alguna marca?")
            if tiene_marca:
                nombre_marca = st.text_input("Nombre de la marca")

    if tipo_contrato == "Obsequio":
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            ciudad = st.text_input("Ciudad de domicilio *", placeholder="ejemplo: Medellín")
        with col_c2:
            ciudad_expedicion_cedula = st.text_input("Ciudad de expedición de la cédula *", placeholder="ejemplo: Medellín")

# ---------------------------------------------------------------------------
# SECCIÓN 3 – PONENTE: datos del evento y la ponencia
# ---------------------------------------------------------------------------
if tipo_contrato == "Ponente":
    st.markdown('<div class="section-title">3. Datos del evento</div>', unsafe_allow_html=True)
    nombre_evento_ponente = st.text_input("Nombre del evento *", key="nev_ponente")
    fecha_evento_ponente = st.date_input("Fecha del evento *", value=datetime.date.today(), key="fev_ponente")

    st.markdown('<div class="section-title">4. Datos de la ponencia</div>', unsafe_allow_html=True)

    col_np, col_cp = st.columns(2)
    with col_np:
        nombre_ponencia = st.text_input("Nombre de la ponencia *")
    with col_cp:
        cargo_ponente = st.text_input("Cargo del ponente *")

    col_fp, col_hp = st.columns(2)
    with col_fp:
        fecha_ponencia = st.date_input("Fecha de la ponencia *", value=datetime.date.today())
    with col_hp:
        horario_charla = st.text_input("Horario *", placeholder="ej: 2:00 p.m. - 3:00 p.m.")

    col_mod, col_dur = st.columns(2)
    with col_mod:
        modalidad_ponencia = st.selectbox("Modalidad", ["Presencial", "Virtual", "Híbrido"])
    with col_dur:
        duracion_ponencia = st.text_input(
            "Duración", placeholder="ej: 1 hora, 2 horas 30 minutos"
        )

    lugar_ponencia = st.text_input("Lugar específico *")
    perfil_asistentes = st.text_area("Perfil de los asistentes *", height=80)
    audiencia_estimada = st.number_input("Audiencia estimada *", min_value=1, value=50, step=1)

    st.markdown("**Apoyos audiovisuales disponibles:**")
    _APOYOS_OPCIONES = [
        "TV",
        "Proyección",
        "Micrófono inalámbrico y de diadema",
        "Amplificación",
        "Control para pasar las diapositivas y retorno",
        "Silla elegante y mesa de café",
        "Video beam",
    ]
    apoyos_sel = st.multiselect("Seleccionar apoyos", _APOYOS_OPCIONES, key="apoyos_sel")
    otros_check = st.checkbox("Otros apoyos", key="otros_apoyos_check")
    otros_texto = ""
    if otros_check:
        otros_texto = st.text_input("Describir otros apoyos", key="otros_apoyos_texto")

    _lista_apoyos = list(apoyos_sel)
    if otros_texto.strip():
        _lista_apoyos.append(otros_texto.strip())
    if len(_lista_apoyos) == 0:
        apoyos_audiovisuales = ""
    elif len(_lista_apoyos) == 1:
        apoyos_audiovisuales = _lista_apoyos[0]
    else:
        apoyos_audiovisuales = ", ".join(_lista_apoyos[:-1]) + " y " + _lista_apoyos[-1]

# ---------------------------------------------------------------------------
# SECCIÓN 3 – INFORMACIÓN DEL EVENTO (solo Canje)
# ---------------------------------------------------------------------------
nombre_evento = ""
fecha_evento = datetime.date.today()
horario_evento = ""
hora_entrega = ""

if tipo_contrato == "Canje":
    st.markdown('<div class="section-title">3. Información del evento</div>', unsafe_allow_html=True)
    nombre_evento = st.text_input("Nombre del evento *")
    fecha_evento = st.date_input("Fecha del evento *", value=datetime.date.today())
    horario_evento = st.text_input("Horario del evento *", placeholder="ejemplo: 6:00 p.m. hasta las 9:00 p.m.")
    hora_entrega = st.text_input("Hora de entrega de productos/servicios *", placeholder="ejemplo: 9:00 a.m.")

items_a = []
total_a = 0

if tipo_contrato == "Canje":
    # -------------------------------------------------------------------------
    # SECCIÓN 4 – BLOQUE A (Canje)
    # -------------------------------------------------------------------------
    st.markdown('<div class="section-title">📦 4. Lo que entrega el patrocinador (Bloque A)</div>', unsafe_allow_html=True)
    st.caption("Agrega cada producto o servicio que entregará el patrocinador.")

    if st.button("+ Agregar ítem", key="add_item_a"):
        st.session_state["items_bloque_a"].append({
            "tipo": "Producto",
            "descripcion": "",
            "cantidad": 1,
            "valor_unitario": 0,
        })
        st.rerun()

    items_a = st.session_state["items_bloque_a"]
    to_delete = None

    for i, item in enumerate(items_a):
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                tipo_item = st.selectbox(
                    "Tipo", ["Producto", "Servicio"],
                    index=0 if item["tipo"] == "Producto" else 1,
                    key=f"tipo_{i}"
                )
            with col2:
                if st.button("✕ Eliminar", key=f"del_{i}"):
                    to_delete = i

            items_a[i]["tipo"] = tipo_item
            items_a[i]["descripcion"] = st.text_input(
                "Descripción *", value=item["descripcion"], key=f"desc_{i}"
            )

            if tipo_item == "Producto":
                col_c, col_v = st.columns(2)
                with col_c:
                    items_a[i]["cantidad"] = st.number_input(
                        "Cantidad", min_value=1, value=max(1, int(item["cantidad"])),
                        step=1, key=f"cant_{i}"
                    )
                with col_v:
                    items_a[i]["valor_unitario"] = st.number_input(
                        "Valor unitario ($)", min_value=0, value=int(item["valor_unitario"]),
                        step=1000, key=f"val_{i}"
                    )
                subtotal = items_a[i]["cantidad"] * items_a[i]["valor_unitario"]
            else:
                items_a[i]["cantidad"] = 1
                items_a[i]["valor_unitario"] = st.number_input(
                    "Valor del servicio ($)", min_value=0, value=int(item["valor_unitario"]),
                    step=1000, key=f"val_{i}"
                )
                subtotal = items_a[i]["valor_unitario"]

            if subtotal > 0:
                st.caption(f"Subtotal: **${subtotal:,}".replace(",", ".") + "**")

    if to_delete is not None:
        st.session_state["items_bloque_a"].pop(to_delete)
        st.rerun()

    total_a = sum(
        (it["cantidad"] * it["valor_unitario"] if it["tipo"] == "Producto" else it["valor_unitario"])
        for it in items_a
    )
    st.markdown(
        f'<div class="total-box">Total Bloque A: ${total_a:,}'.replace(",", ".") + '</div>',
        unsafe_allow_html=True
    )

elif tipo_contrato == "Obsequio":
    # -------------------------------------------------------------------------
    # SECCIÓN 3 – BLOQUE PRODUCTOS (Obsequio)
    # -------------------------------------------------------------------------
    st.markdown('<div class="section-title">📦 3. Productos obsequiados</div>', unsafe_allow_html=True)
    st.caption("Agrega cada producto o servicio que se obsequiará.")

    if st.button("+ Agregar ítem", key="add_item_obs"):
        st.session_state["items_obsequio"].append({
            "tipo": "Producto",
            "descripcion": "",
            "cantidad": 1,
            "valor_unitario": 0,
        })
        st.rerun()

    items_obs = st.session_state["items_obsequio"]
    to_delete_obs = None

    for i, item in enumerate(items_obs):
        with st.container(border=True):
            col1, col2 = st.columns([3, 1])
            with col1:
                tipo_item = st.selectbox(
                    "Tipo", ["Producto", "Servicio"],
                    index=0 if item["tipo"] == "Producto" else 1,
                    key=f"obs_tipo_{i}"
                )
            with col2:
                if st.button("✕ Eliminar", key=f"obs_del_{i}"):
                    to_delete_obs = i

            items_obs[i]["tipo"] = tipo_item
            items_obs[i]["descripcion"] = st.text_input(
                "Descripción *", value=item["descripcion"], key=f"obs_desc_{i}"
            )

            if tipo_item == "Producto":
                col_c, col_v = st.columns(2)
                with col_c:
                    items_obs[i]["cantidad"] = st.number_input(
                        "Cantidad", min_value=1, value=max(1, int(item["cantidad"])),
                        step=1, key=f"obs_cant_{i}"
                    )
                with col_v:
                    items_obs[i]["valor_unitario"] = st.number_input(
                        "Valor unitario ($)", min_value=0, value=int(item["valor_unitario"]),
                        step=1000, key=f"obs_val_{i}"
                    )
                subtotal = items_obs[i]["cantidad"] * items_obs[i]["valor_unitario"]
            else:
                items_obs[i]["cantidad"] = 1
                items_obs[i]["valor_unitario"] = st.number_input(
                    "Valor del servicio ($)", min_value=0, value=int(item["valor_unitario"]),
                    step=1000, key=f"obs_val_{i}"
                )
                subtotal = items_obs[i]["valor_unitario"]

            if subtotal > 0:
                st.caption(f"Subtotal: **${subtotal:,}".replace(",", ".") + "**")

    if to_delete_obs is not None:
        st.session_state["items_obsequio"].pop(to_delete_obs)
        st.rerun()

    total_obs = sum(
        (it["cantidad"] * it["valor_unitario"] if it["tipo"] == "Producto" else it["valor_unitario"])
        for it in items_obs
    )
    st.markdown(
        f'<div class="total-box">Total: ${total_obs:,}'.replace(",", ".") + '</div>',
        unsafe_allow_html=True
    )

# ---------------------------------------------------------------------------
# SECCIÓN 5 – BLOQUE B (solo Canje)
# ---------------------------------------------------------------------------
if tipo_contrato == "Canje":
    st.markdown('<div class="section-title">🎁 5. Lo que da Seres al patrocinador (Bloque B)</div>', unsafe_allow_html=True)
    st.caption("Selecciona qué le dará Seres. Los precios son fijos.")

items_b_sel = []
total_b = 0
fecha_pub_inicio = fecha_contrato
fecha_pub_fin = fecha_contrato + datetime.timedelta(days=90)

if tipo_contrato == "Canje":
    for precio_item in precios_data:
        pid = precio_item["id"]
        es_stand = precio_item.get("es_stand", False)
        precios_ig = precio_item.get("precios_ig")

        if es_stand:
            precio_label = f"{precio_item['nombre']} — $290.000/m²/día"
        elif precios_ig:
            p_fmt = f"${precios_ig['principal']:,}".replace(",", ".")
            s_fmt = f"${precios_ig['secundaria']:,}".replace(",", ".")
            precio_label = f"{precio_item['nombre']} — Principal {p_fmt} · Secundaria {s_fmt}"
        else:
            precio_fmt = f"${precio_item['precio']:,}".replace(",", ".")
            precio_label = f"{precio_item['nombre']} — {precio_fmt}"

        seleccionado = st.checkbox(precio_label, key=f"chk_{pid}")

        if seleccionado:
            if es_stand:
                col_m2, col_dias = st.columns(2)
                with col_m2:
                    m2 = st.number_input("Metros cuadrados (m²)", min_value=1, value=1, step=1, key=f"m2_{pid}")
                with col_dias:
                    dias = st.number_input("Número de días", min_value=1, value=1, step=1, key=f"dias_{pid}")
                subtotal_b = 290000 * m2 * dias
                st.caption(f"Subtotal stand: **${subtotal_b:,}**".replace(",", "."))
                items_b_sel.append({"id": pid, "m2": m2, "dias": dias})
            elif precios_ig:
                col_p, col_s = st.columns(2)
                with col_p:
                    qty_principal = st.number_input(
                        "Cantidad Principal (@sereseafit)",
                        min_value=0, value=1, step=1, key=f"qty_p_{pid}"
                    )
                with col_s:
                    qty_secundaria = st.number_input(
                        "Cantidad Secundaria (@sevaleser.eafit)",
                        min_value=0, value=0, step=1, key=f"qty_s_{pid}"
                    )
                subtotal_b = qty_principal * precios_ig["principal"] + qty_secundaria * precios_ig["secundaria"]
                st.caption(f"Subtotal: **${subtotal_b:,}**".replace(",", "."))
                items_b_sel.append({"id": pid, "qty_principal": qty_principal, "qty_secundaria": qty_secundaria})
            else:
                cantidad_b = st.number_input(
                    "Cantidad", min_value=1, value=1, step=1, key=f"qty_{pid}"
                )
                subtotal_b = precio_item["precio"] * cantidad_b
                st.caption(f"Subtotal: **${subtotal_b:,}**".replace(",", "."))
                items_b_sel.append({"id": pid, "cantidad": cantidad_b})
            total_b += subtotal_b

    st.markdown("**Fechas de publicación:**")
    col_fi, col_ff = st.columns(2)
    with col_fi:
        fecha_pub_inicio = st.date_input(
            "Fecha inicio de publicación",
            value=fecha_contrato
        )
    with col_ff:
        fecha_pub_fin = st.date_input(
            "Fecha fin de publicación",
            value=fecha_contrato + datetime.timedelta(days=90)
        )

    st.markdown(
        f'<div class="total-box">Total Bloque B: ${total_b:,}'.replace(",", ".") + '</div>',
        unsafe_allow_html=True
    )

# ---------------------------------------------------------------------------
# SECCIÓN 6 – GENERACIÓN
# ---------------------------------------------------------------------------
st.markdown('<div class="section-title">6. Generar contrato</div>', unsafe_allow_html=True)
st.markdown("")

if st.button("📄 Generar Contrato", type="primary"):
    errores = []

    if tipo_contrato == "Ponente":
        if not nombre_ponente.strip():
            errores.append("El nombre del ponente es obligatorio.")
        if not numero_id_ponente.strip():
            errores.append("El número de identificación del ponente es obligatorio.")
        if not nombre_evento_ponente.strip():
            errores.append("El nombre del evento es obligatorio.")
        if not nombre_ponencia.strip():
            errores.append("El nombre de la ponencia es obligatorio.")
        if not cargo_ponente.strip():
            errores.append("El cargo del ponente es obligatorio.")
        if not horario_charla.strip():
            errores.append("El horario de la charla es obligatorio.")
        if not lugar_ponencia.strip():
            errores.append("El lugar específico de la ponencia es obligatorio.")
        if not perfil_asistentes.strip():
            errores.append("El perfil de los asistentes es obligatorio.")

    elif tipo_contrato in ("Canje", "Obsequio"):
        # Validaciones comunes Canje/Obsequio
        if not nombre_empresa.strip():
            errores.append("El nombre de la empresa/persona es obligatorio.")
        if not identificacion.strip():
            errores.append("La identificación (NIT/cédula) es obligatoria.")
        if tipo_persona == "Persona Jurídica" and not nombre_rep_legal.strip():
            errores.append("El nombre del representante legal es obligatorio.")

        if tipo_contrato == "Canje":
            if not nombre_evento.strip():
                errores.append("El nombre del evento es obligatorio.")
            if fecha_evento < fecha_contrato:
                errores.append("La fecha del evento no puede ser anterior a la fecha del contrato.")
            if not items_a:
                errores.append("Debes agregar al menos un ítem en el Bloque A.")
            else:
                for idx, it in enumerate(items_a, 1):
                    if not it["descripcion"].strip():
                        errores.append(f"El ítem #{idx} del Bloque A no tiene descripción.")
                    if it["valor_unitario"] <= 0:
                        errores.append(f"El ítem #{idx} del Bloque A debe tener un valor mayor a cero.")
            if not items_b_sel:
                errores.append("Debes seleccionar al menos un ítem en el Bloque B.")
            else:
                for it in items_b_sel:
                    if "qty_principal" in it or "qty_secundaria" in it:
                        if int(it.get("qty_principal", 0)) + int(it.get("qty_secundaria", 0)) == 0:
                            nombre_it = next(p["nombre"] for p in precios_data if p["id"] == it["id"])
                            errores.append(f'"{nombre_it}" está marcado pero ambas cantidades son 0.')

        elif tipo_contrato == "Obsequio":
            if tipo_persona == "Persona Jurídica" and not cedula_rep_legal.strip():
                errores.append("La cédula del representante legal es obligatoria.")
            if not ciudad.strip():
                errores.append("La ciudad de domicilio es obligatoria.")
            if not ciudad_expedicion_cedula.strip():
                errores.append("La ciudad de expedición de la cédula es obligatoria.")
            items_obs = st.session_state.get("items_obsequio", [])
            if not items_obs:
                errores.append("Debes agregar al menos un producto en la lista de obsequios.")
            else:
                for idx, it in enumerate(items_obs, 1):
                    if not it["descripcion"].strip():
                        errores.append(f"El ítem #{idx} no tiene descripción.")
                    if it["valor_unitario"] <= 0:
                        errores.append(f"El ítem #{idx} debe tener un valor mayor a cero.")

    if errores:
        for err in errores:
            st.error(err)
    else:
        try:
            from generator import (
                generar_contrato, generar_contrato_obsequio,
                generar_contratos_ponente, crear_placeholders,
            )
            crear_placeholders()

            if tipo_contrato == "Canje":
                datos = {
                    "tipo_persona": tipo_persona,
                    "fecha_contrato": fecha_contrato,
                    "nombre_empresa": nombre_empresa.strip(),
                    "identificacion": identificacion.strip(),
                    "nombre_rep_legal": nombre_rep_legal.strip(),
                    "nombre_marca": nombre_marca.strip(),
                    "nombre_evento": nombre_evento.strip(),
                    "fecha_evento": fecha_evento,
                    "horario_evento": horario_evento.strip(),
                    "hora_entrega": hora_entrega.strip(),
                    "items_bloque_a": items_a,
                    "items_bloque_b": items_b_sel,
                    "fecha_pub_inicio": fecha_pub_inicio,
                    "fecha_pub_fin": fecha_pub_fin,
                }
                docx_bytes = generar_contrato(datos)
                nombre_archivo = (
                    f"Contrato_Canje_{nombre_empresa.strip().replace(' ', '_')}"
                    f"_{fecha_contrato.strftime('%Y%m%d')}.docx"
                )
                st.success("¡Contrato generado exitosamente!")
                st.download_button(
                    label="⬇️ Descargar contrato Word",
                    data=docx_bytes,
                    file_name=nombre_archivo,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )

            elif tipo_contrato == "Obsequio":
                datos = {
                    "tipo_persona": tipo_persona,
                    "fecha_contrato": fecha_contrato,
                    "nombre_empresa": nombre_empresa.strip(),
                    "identificacion": identificacion.strip(),
                    "nombre_rep_legal": nombre_rep_legal.strip(),
                    "cedula_rep_legal": cedula_rep_legal.strip(),
                    "ciudad": ciudad.strip(),
                    "ciudad_expedicion_cedula": ciudad_expedicion_cedula.strip(),
                    "items_productos": st.session_state["items_obsequio"],
                }
                docx_bytes = generar_contrato_obsequio(datos)
                nombre_archivo = (
                    f"Contrato_Obsequio_{nombre_empresa.strip().replace(' ', '_')}"
                    f"_{fecha_contrato.strftime('%Y%m%d')}.docx"
                )
                st.success("¡Contrato generado exitosamente!")
                st.download_button(
                    label="⬇️ Descargar contrato Word",
                    data=docx_bytes,
                    file_name=nombre_archivo,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )

            elif tipo_contrato == "Ponente":
                datos = {
                    "fecha_contrato": fecha_contrato,
                    "nombre_ponente": nombre_ponente.strip(),
                    "tipo_id_ponente": tipo_id_ponente,
                    "numero_id_ponente": numero_id_ponente.strip(),
                    "nombre_evento": nombre_evento_ponente.strip(),
                    "fecha_evento": fecha_evento_ponente,
                    "cargo_ponente": cargo_ponente.strip(),
                    "nombre_ponencia": nombre_ponencia.strip(),
                    "fecha_ponencia": fecha_ponencia,
                    "horario_charla": horario_charla.strip(),
                    "modalidad_ponencia": modalidad_ponencia,
                    "lugar_ponencia": lugar_ponencia.strip(),
                    "duracion_ponencia": duracion_ponencia,
                    "perfil_asistentes": perfil_asistentes.strip(),
                    "apoyos_audiovisuales": apoyos_audiovisuales,
                    "audiencia_estimada": str(audiencia_estimada),
                }
                carta_bytes, aut_bytes = generar_contratos_ponente(datos)
                nombre_base = nombre_ponente.strip().replace(" ", "_")
                fecha_str = fecha_contrato.strftime("%Y%m%d")
                st.success("¡Documentos generados exitosamente!")
                st.download_button(
                    label="⬇️ Descargar carta al ponente",
                    data=carta_bytes,
                    file_name=f"Ponente_Carta_{nombre_base}_{fecha_str}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
                st.download_button(
                    label="⬇️ Descargar autorización de marca",
                    data=aut_bytes,
                    file_name=f"Ponente_Autorizacion_{nombre_base}_{fecha_str}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )

        except FileNotFoundError as e:
            st.error(
                f"No se encontró el template. Verifica que el archivo existe en templates/. Detalle: {e}"
            )
        except Exception as e:
            st.error(f"Error al generar el contrato: {e}")
