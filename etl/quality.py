"""CALIDAD DE DATOS: mide los datos antes y después de limpiar, y genera un reporte.

El reporte (output/reporte_calidad.md) sirve como evidencia de que el proceso
cumple las reglas de calidad y deja documentado qué se rechazó y por qué.
"""
from datetime import datetime
from pathlib import Path

import pandas as pd


def validar_limpios(limpios: pd.DataFrame) -> list[tuple[str, bool]]:
    """Reglas que los datos limpios DEBEN cumplir antes de cargarse."""
    return [
        ("Sin valores nulos", not limpios.isna().any().any()),
        ("Sin duplicados (cliente + mes)", not limpios.duplicated(["cliente_id", "mes"]).any()),
        ("Consumo mayor o igual a 0", bool((limpios["consumo_mb"] >= 0).all())),
        ("Teléfonos de 8 dígitos", bool(limpios["telefono"].str.fullmatch(r"\d{8}").all())),
        ("Cada cliente pertenece a una sola sede", bool((limpios.groupby("cliente_id")["sede"].nunique() == 1).all())),
    ]


def generar_reporte(crudos: pd.DataFrame, limpios: pd.DataFrame, rechazados: pd.DataFrame,
                    reglas: list[tuple[str, bool]], ruta: Path) -> None:
    duplicados = len(crudos) - len(rechazados) - len(limpios)
    lineas = [
        "# Reporte de calidad de datos",
        "",
        f"Generado: {datetime.now():%Y-%m-%d %H:%M}",
        "",
        "## Resumen",
        "",
        "| Métrica | Valor |",
        "|---|---|",
        f"| Filas leídas (3 sedes) | {len(crudos):,} |",
        f"| Filas rechazadas | {len(rechazados):,} |",
        f"| Duplicados eliminados | {duplicados:,} |",
        f"| Filas cargadas | {len(limpios):,} |",
        f"| % de filas aprovechadas | {len(limpios) / len(crudos):.1%} |",
        "",
        "## Filas leídas por sede",
        "",
        "| Sede | Filas |",
        "|---|---|",
        *[f"| {s} | {n:,} |" for s, n in crudos["sede"].value_counts().sort_index().items()],
        "",
        "## Motivos de rechazo",
        "",
        "| Motivo | Filas |",
        "|---|---|",
        *[f"| {m} | {n:,} |" for m, n in rechazados["motivo"].value_counts().items()],
        "",
        "El detalle de cada fila rechazada está en `output/rechazados.csv`.",
        "",
        "## Reglas de calidad sobre los datos cargados",
        "",
        "| Regla | Resultado |",
        "|---|---|",
        *[f"| {r} | {'✅ Cumple' if ok else '❌ Falla'} |" for r, ok in reglas],
        "",
    ]
    ruta.write_text("\n".join(lineas), encoding="utf-8")
