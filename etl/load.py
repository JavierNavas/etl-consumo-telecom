"""CARGA: guarda los datos limpios en una base de datos SQL (modelo estrella)
y exporta un Excel listo para Power BI.

Se usa SQLite para que el proyecto corra sin instalar nada. El esquema
(sql/schema.sql) es SQL estándar y se puede llevar a PostgreSQL, SQL Server
o BigQuery con cambios mínimos.
"""
import sqlite3
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent


def cargar_sqlite(limpios: pd.DataFrame, ruta_db: Path) -> None:
    ruta_db.unlink(missing_ok=True)  # carga completa: el proceso se puede repetir sin duplicar datos
    with sqlite3.connect(ruta_db) as con:
        con.executescript((RAIZ / "sql" / "schema.sql").read_text(encoding="utf-8"))

        sedes = sorted(limpios["sede"].unique())
        con.executemany("INSERT INTO dim_sede (nombre) VALUES (?)", [(s,) for s in sedes])
        planes = sorted(limpios["plan"].unique())
        con.executemany("INSERT INTO dim_plan (nombre) VALUES (?)", [(p,) for p in planes])
        sede_id = dict(con.execute("SELECT nombre, sede_id FROM dim_sede").fetchall())
        plan_id = dict(con.execute("SELECT nombre, plan_id FROM dim_plan").fetchall())

        # Datos del cliente: se toma el registro del mes más reciente
        clientes = limpios.sort_values("mes").groupby("cliente_id").last().reset_index()
        con.executemany(
            "INSERT INTO dim_cliente (cliente_id, nombre, telefono, sede_id, plan_id) VALUES (?, ?, ?, ?, ?)",
            [(int(c.cliente_id), c.nombre, c.telefono, sede_id[c.sede], plan_id[c.plan])
             for c in clientes.itertuples()],
        )
        con.executemany(
            "INSERT INTO fact_consumo (cliente_id, mes, consumo_mb) VALUES (?, ?, ?)",
            [(int(r.cliente_id), r.mes.strftime("%Y-%m-%d"), float(r.consumo_mb)) for r in limpios.itertuples()],
        )


def exportar_excel(ruta_db: Path, ruta_xlsx: Path) -> None:
    """Ejecuta las consultas de sql/consultas.sql y guarda cada resultado en una hoja."""
    texto = (RAIZ / "sql" / "consultas.sql").read_text(encoding="utf-8")
    consultas = {}
    for bloque in texto.split("-- hoja:")[1:]:
        nombre, _, sql = bloque.partition("\n")
        consultas[nombre.strip()] = sql.strip().rstrip(";")

    with sqlite3.connect(ruta_db) as con, pd.ExcelWriter(ruta_xlsx, engine="openpyxl") as xls:
        for hoja, sql in consultas.items():
            df = pd.read_sql_query(sql, con)
            df.to_excel(xls, sheet_name=hoja, index=False)
            ws = xls.sheets[hoja]
            for col in ws.columns:
                ancho = max(len(str(c.value or "")) for c in col)
                ws.column_dimensions[col[0].column_letter].width = min(ancho + 2, 40)
            ws.freeze_panes = "A2"
