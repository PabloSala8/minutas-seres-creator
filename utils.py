from num2words import num2words
import re


MESES = {
    1: "enero", 2: "febrero", 3: "marzo", 4: "abril",
    5: "mayo", 6: "junio", 7: "julio", 8: "agosto",
    9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"
}


def numero_a_letras(n: int) -> str:
    """Convierte un número entero a letras en español en mayúsculas + 'PESOS COLOMBIANOS'."""
    texto = num2words(int(n), lang="es")
    # Normalizar: reemplazar "uno" al final de millones/miles por "un"
    texto = re.sub(r'\buno\b', 'un', texto)
    return texto.upper() + " PESOS COLOMBIANOS"


def formatear_numero(n: int) -> str:
    """Formatea un número como precio con puntos de miles. Ej: 1300000 -> '$1.300.000'"""
    return "$" + f"{int(n):,}".replace(",", ".")


def formatear_fecha_contrato(fecha) -> str:
    """Retorna fecha en formato '13 de marzo de 2026'."""
    return f"{fecha.day} de {MESES[fecha.month]} de {fecha.year}"


def formatear_fecha_evento(fecha) -> str:
    """Retorna fecha con día en número y letras. Ej: '25 (veinticinco) de marzo de 2026'."""
    dia_letras = num2words(fecha.day, lang="es")
    return f"{fecha.day} ({dia_letras}) de {MESES[fecha.month]} de {fecha.year}"


def formatear_fecha_simple(fecha) -> str:
    """Retorna fecha simple. Ej: '25 de marzo de 2026'."""
    return f"{fecha.day} de {MESES[fecha.month]} de {fecha.year}"
