# Generador de Contratos — Seres EAFIT

Aplicación web interna para generar contratos en formato Word (.docx) de manera rápida y sin errores. Desarrollada con Streamlit.

---

## ¿Qué hace?

Permite diligenciar un formulario con los datos del contrato y descarga automáticamente el documento Word listo para firmar, con todas las variables reemplazadas en negrilla.

### Tipos de contrato disponibles

| Tipo | Descripción | Documentos generados |
|---|---|---|
| **Canje** | Intercambio de productos/servicios entre el patrocinador y Seres | 1 contrato |
| **Obsequio** | Donación de productos por parte de una empresa o persona | 1 contrato |
| **Ponente** | Invitación formal a un conferencista | 2 documentos: carta + autorización de marca |

---

## Estructura del proyecto

```
seres-contratos/
├── app.py              # Interfaz de usuario (Streamlit)
├── generator.py        # Lógica de generación de documentos Word
├── utils.py            # Funciones auxiliares (fechas, formato de números)
├── precios.json        # Precios de los ítems del Bloque B (Canje)
├── requirements.txt    # Dependencias Python
├── assets/
│   └── LOGO SERES.jpeg
└── templates/
    ├── obsequio.docx          # Plantilla contrato Obsequio
    ├── ponente.docx           # Plantilla carta al ponente
    ├── ponente_aut.docx       # Plantilla autorización de marca (ponente)
    ├── donacion.docx          # Plantilla (pendiente de habilitar)
    └── patrocinio_dinero.docx # Plantilla (pendiente de habilitar)
```

---

## Cómo correrlo localmente

### 1. Clonar el repositorio

```bash
git clone https://github.com/PabloSala8/minutas-seres-creator.git
cd minutas-seres-creator
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### 3. Correr la aplicación

```bash
streamlit run app.py
```

La app abre automáticamente en el navegador en `http://localhost:8501`.

---

## Cómo agregar un nuevo tipo de contrato

1. Crear la plantilla Word en `templates/` con los marcadores entre `{{dobles llaves}}`.
2. Agregar la lógica de generación en `generator.py`.
3. Agregar el tipo al selectbox y el formulario en `app.py`.

---

## Despliegue en Streamlit Community Cloud

1. Hacer push del proyecto a GitHub.
2. Ir a [share.streamlit.io](https://share.streamlit.io) e iniciar sesión con GitHub.
3. Seleccionar el repositorio `PabloSala8/minutas-seres-creator`.
4. En **Main file path** escribir `app.py`.
5. Clic en **Deploy**.

Streamlit instala las dependencias automáticamente desde `requirements.txt`.

---

## Dependencias principales

- [Streamlit](https://streamlit.io/) — interfaz web
- [python-docx](https://python-docx.readthedocs.io/) — manipulación de archivos Word
- [num2words](https://github.com/savoirfairelinux/num2words) — números en letras (para valores en pesos)
