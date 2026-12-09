"""EXTRACCIÓN: lee el archivo de cada sede y lo lleva a un formato común de columnas.

No limpia los valores todavía (eso es trabajo de transform.py); solo renombra
columnas y agrega la sede de origen, para que las 3 fuentes se puedan unir.
"""
from pathlib import Path

import pandas as pd

COLUMNAS = ["sede", "cliente_id", "nombre", "telefono", "plan", "fecha", "consumo"]


def leer_central(ruta: Path) -> pd.DataFrame:
    df = pd.read_csv(ruta, dtype=str, encoding="utf-8")
    df = df.rename(columns={"consumo_mb": "consumo"})
    df["consumo"] = df["consumo"].where(df["consumo"].isna(), df["consumo"] + " MB")
    df["sede"] = "Central"
    return df[COLUMNAS]


def leer_xela(ruta: Path) -> pd.DataFrame:
    df = pd.read_csv(ruta, sep=";", dtype=str, encoding="latin-1")
    df = df.rename(columns={
        "ID_CLIENTE": "cliente_id", "NOMBRE_CLIENTE": "nombre", "TEL": "telefono",
        "PLAN": "plan", "FECHA": "fecha", "CONSUMO_GB": "consumo",
    })
    df["consumo"] = df["consumo"].where(df["consumo"].isna(), df["consumo"] + " GB")
    df["sede"] = "Xela"
    return df[COLUMNAS]


def leer_escuintla(ruta: Path) -> pd.DataFrame:
    df = pd.read_excel(ruta, dtype=str)
    df = df.rename(columns={
        "Cliente": "cliente_id", "Nombre": "nombre", "Teléfono": "telefono",
        "Plan": "plan", "Mes": "fecha", "Consumo": "consumo",
    })
    df["sede"] = "Escuintla"
    return df[COLUMNAS]


def extraer(carpeta_raw: Path) -> pd.DataFrame:
    partes = [
        leer_central(carpeta_raw / "sede_central.csv"),
        leer_xela(carpeta_raw / "sede_xela.csv"),
        leer_escuintla(carpeta_raw / "sede_escuintla.xlsx"),
    ]
    return pd.concat(partes, ignore_index=True)
