"""DASHBOARD WEB: arma web/index.html con los resultados del pipeline.

Lee el detalle de consumo de la base de datos y el resumen de calidad, y los
inserta como JSON en web/plantilla.html. La página calcula los totales en el
navegador, así los filtros (sede, plan, meses) funcionan sin servidor y se
puede publicar en Vercel, GitHub Pages o abrir directo en el navegador.
"""
import json
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def generar_dashboard(ruta_db: Path, resumen_calidad: dict, ruta_html: Path) -> None:
    with sqlite3.connect(ruta_db) as con:
        filas = con.execute("""
            SELECT substr(f.mes, 1, 7), s.nombre, p.nombre, c.cliente_id, c.nombre, ROUND(f.consumo_mb, 1)
            FROM fact_consumo f
            JOIN dim_cliente c ON c.cliente_id = f.cliente_id
            JOIN dim_sede s ON s.sede_id = c.sede_id
            JOIN dim_plan p ON p.plan_id = c.plan_id
            ORDER BY f.mes, s.nombre, c.cliente_id""").fetchall()

    datos = {
        "calidad": resumen_calidad,
        # Filas compactas: [mes, sede, plan, cliente_id, cliente, consumo_mb]
        "detalle": [list(f) for f in filas],
    }
    plantilla = (RAIZ / "web" / "plantilla.html").read_text(encoding="utf-8")
    html = plantilla.replace("/*__DATOS__*/null", json.dumps(datos, ensure_ascii=False, separators=(",", ":")))
    ruta_html.write_text(html, encoding="utf-8")
