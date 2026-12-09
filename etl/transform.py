"""TRANSFORMACIÓN: limpia y normaliza los datos unificados.

Reglas:
  - nombre:    sin espacios extra, formato Título ("ana lópez" -> "Ana López").
  - telefono:  solo los 8 dígitos guatemaltecos ("+502 5555-1234" -> "55551234").
  - plan:      uno de los 3 planes oficiales, sin importar mayúsculas, tildes o guiones.
  - fecha:     primer día del mes (acepta "2026-01-15", "15/01/2026" y "2026-01").
  - consumo:   siempre en MB (acepta "850 MB", "1.5 GB" y "1,250 GB").

Las filas que no cumplen las reglas no se pierden: se separan con el motivo
del rechazo para poder revisarlas.
"""
import re
import unicodedata

import pandas as pd

PLANES_VALIDOS = {
    "prepago": "Prepago",
    "pospagobasico": "Pospago Básico",
    "pospagoplus": "Pospago Plus",
}


def _sin_tildes(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn")


def normalizar_nombre(nombre) -> str | None:
    if pd.isna(nombre) or not str(nombre).strip():
        return None
    return " ".join(str(nombre).split()).title()


def normalizar_telefono(telefono) -> str | None:
    if pd.isna(telefono):
        return None
    digitos = re.sub(r"\D", "", str(telefono))
    if len(digitos) == 11 and digitos.startswith("502"):
        digitos = digitos[3:]
    return digitos if len(digitos) == 8 else None


def normalizar_plan(plan) -> str | None:
    if pd.isna(plan):
        return None
    clave = re.sub(r"[^a-z]", "", _sin_tildes(str(plan).lower()).replace("+", "plus"))
    return PLANES_VALIDOS.get(clave)


def normalizar_fecha(fecha) -> pd.Timestamp | None:
    if pd.isna(fecha):
        return None
    texto = str(fecha).strip()
    for formato in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m"):
        try:
            return pd.to_datetime(texto, format=formato).to_period("M").to_timestamp()
        except ValueError:
            continue
    return None


def consumo_a_mb(consumo) -> float | None:
    if pd.isna(consumo):
        return None
    m = re.fullmatch(r"\s*(-?[\d.,]+)\s*(MB|GB)\s*", str(consumo), flags=re.IGNORECASE)
    if not m:
        return None
    valor = float(m.group(1).replace(",", "."))
    return round(valor * 1024 if m.group(2).upper() == "GB" else valor, 1)


def transformar(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve (datos_limpios, rechazados)."""
    out = pd.DataFrame({
        "sede": df["sede"],
        "cliente_id": pd.to_numeric(df["cliente_id"], errors="coerce").astype("Int64"),
        "nombre": df["nombre"].map(normalizar_nombre),
        "telefono": df["telefono"].map(normalizar_telefono),
        "plan": df["plan"].map(normalizar_plan),
        "mes": df["fecha"].map(normalizar_fecha),
        "consumo_mb": df["consumo"].map(consumo_a_mb),
    })

    motivo = pd.Series("", index=out.index)
    reglas = {
        "cliente_id inválido": out["cliente_id"].isna(),
        "teléfono inválido": out["telefono"].isna(),
        "plan desconocido": out["plan"].isna(),
        "fecha inválida": out["mes"].isna(),
        "consumo vacío": out["consumo_mb"].isna(),
        "consumo negativo": out["consumo_mb"] < 0,
    }
    for texto, mascara in reglas.items():
        motivo[mascara.fillna(False)] += texto + "; "

    rechazados = df[motivo != ""].assign(motivo=motivo[motivo != ""].str.rstrip("; "))
    limpios = out[motivo == ""].drop_duplicates(subset=["cliente_id", "mes"]).reset_index(drop=True)
    return limpios, rechazados.reset_index(drop=True)
