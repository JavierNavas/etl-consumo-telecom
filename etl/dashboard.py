"""DASHBOARD WEB: arma web/index.html con los resultados del pipeline.

Lee la base de datos y el resumen de calidad, y los inserta como JSON en
web/plantilla.html. El resultado es una página estática (sin servidor) que se
puede publicar en Vercel, GitHub Pages o abrir directo en el navegador.
"""
import json
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _filas(con, sql):
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, fila)) for fila in cur.fetchall()]


def generar_dashboard(ruta_db: Path, resumen_calidad: dict, ruta_html: Path) -> None:
    with sqlite3.connect(ruta_db) as con:
        datos = {
            "calidad": resumen_calidad,
            "sede_mes": _filas(con, """
                SELECT s.nombre AS sede, f.mes, ROUND(SUM(f.consumo_mb) / 1024, 1) AS gb
                FROM fact_consumo f
                JOIN dim_cliente c ON c.cliente_id = f.cliente_id
                JOIN dim_sede s ON s.sede_id = c.sede_id
                GROUP BY s.nombre, f.mes ORDER BY f.mes, s.nombre"""),
            "plan": _filas(con, """
                SELECT p.nombre AS plan, COUNT(DISTINCT c.cliente_id) AS clientes,
                       ROUND(AVG(f.consumo_mb) / 1024, 2) AS gb_promedio
                FROM fact_consumo f
                JOIN dim_cliente c ON c.cliente_id = f.cliente_id
                JOIN dim_plan p ON p.plan_id = c.plan_id
                GROUP BY p.nombre ORDER BY gb_promedio DESC"""),
            "top": _filas(con, """
                SELECT c.nombre AS cliente, s.nombre AS sede, p.nombre AS plan,
                       ROUND(SUM(f.consumo_mb) / 1024, 1) AS gb
                FROM fact_consumo f
                JOIN dim_cliente c ON c.cliente_id = f.cliente_id
                JOIN dim_sede s ON s.sede_id = c.sede_id
                JOIN dim_plan p ON p.plan_id = c.plan_id
                GROUP BY c.cliente_id ORDER BY gb DESC LIMIT 10"""),
            "totales": _filas(con, """
                SELECT COUNT(DISTINCT cliente_id) AS clientes,
                       ROUND(SUM(consumo_mb) / 1024 / 1024, 2) AS tb
                FROM fact_consumo""")[0],
        }
    plantilla = (RAIZ / "web" / "plantilla.html").read_text(encoding="utf-8")
    html = plantilla.replace("/*__DATOS__*/null", json.dumps(datos, ensure_ascii=False))
    ruta_html.write_text(html, encoding="utf-8")
