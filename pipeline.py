"""Ejecuta el pipeline ETL completo: extraer -> transformar -> validar -> cargar -> reportar.

Uso:  python pipeline.py
"""
import logging
import sys
from pathlib import Path

from etl.dashboard import generar_dashboard
from etl.extract import extraer
from etl.load import cargar_sqlite, exportar_excel
from etl.quality import generar_reporte, validar_limpios
from etl.transform import transformar

RAIZ = Path(__file__).resolve().parent
RAW = RAIZ / "data" / "raw"
OUTPUT = RAIZ / "output"

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("pipeline")


def main() -> int:
    OUTPUT.mkdir(exist_ok=True)

    crudos = extraer(RAW)
    log.info("Extracción: %s filas leídas de %s sedes", f"{len(crudos):,}", crudos["sede"].nunique())

    limpios, rechazados = transformar(crudos)
    log.info("Transformación: %s filas limpias, %s rechazadas", f"{len(limpios):,}", f"{len(rechazados):,}")
    rechazados.to_csv(OUTPUT / "rechazados.csv", index=False, encoding="utf-8-sig")

    reglas = validar_limpios(limpios)
    generar_reporte(crudos, limpios, rechazados, reglas, OUTPUT / "reporte_calidad.md")
    fallas = [r for r, ok in reglas if not ok]
    if fallas:
        log.error("Calidad: no se carga nada, fallaron las reglas: %s", ", ".join(fallas))
        return 1
    log.info("Calidad: %s de %s reglas cumplidas", len(reglas), len(reglas))

    cargar_sqlite(limpios, OUTPUT / "consumo.db")
    log.info("Carga: datos guardados en output/consumo.db")

    exportar_excel(OUTPUT / "consumo.db", OUTPUT / "reporte_consumo.xlsx")
    log.info("Reporte: output/reporte_consumo.xlsx listo para Power BI")

    resumen = {
        "leidas": len(crudos),
        "rechazadas": len(rechazados),
        "duplicados": len(crudos) - len(rechazados) - len(limpios),
        "cargadas": len(limpios),
        "motivos": {k: int(v) for k, v in rechazados["motivo"].value_counts().items()},
        "reglas": reglas,
    }
    generar_dashboard(OUTPUT / "consumo.db", resumen, RAIZ / "web" / "index.html")
    log.info("Dashboard: web/index.html listo para publicar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
