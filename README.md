# Pipeline ETL: consumo de datos de una empresa de telecomunicaciones

**Dashboard en vivo:** https://etl-consumo-telecom.vercel.app

## En pocas palabras

Una empresa tiene 3 sedes y cada una entrega sus datos en un formato distinto y con errores.
Este proyecto los **junta**, los **limpia**, **revisa que estén correctos** y los **guarda en una base de datos SQL**.
Al final genera un **Excel listo para Power BI** y un **dashboard interactivo** donde se filtra por sede, plan y meses,
se ven los clientes que podrían **subir de plan** y los que **bajaron su consumo** (posibles bajas).

| Qué demuestra | Dónde verlo |
|---|---|
| Diseño de un pipeline ETL | [`pipeline.py`](pipeline.py) y carpeta [`etl/`](etl) |
| Calidad y consistencia de datos | [`etl/quality.py`](etl/quality.py) · [reporte de calidad](output/reporte_calidad.md) |
| SQL y modelado de datos | [`sql/schema.sql`](sql/schema.sql) · [`sql/consultas.sql`](sql/consultas.sql) |
| Documentación de datos | [Diccionario de datos](docs/diccionario_datos.md) |
| Reportería con Excel y Power BI | [`output/reporte_consumo.xlsx`](output/reporte_consumo.xlsx) · [Guía de Power BI](docs/guia_power_bi.md) |
| Pruebas automáticas | [`tests/`](tests) |

![Dashboard](docs/dashboard.png)

## Contexto

Está basado en un caso real en el que trabajé: una empresa de telecomunicaciones con varias sedes y datos
desordenados, que necesitaba una base de datos central para que sus clientes consultaran su consumo de datos.
Los datos de este repositorio son **ficticios** y se generan con un script.

## Qué problema resuelve

Cada sede manda sus datos a su manera:

| Sede | Formato | Consumo | Fecha |
|---|---|---|---|
| Central | CSV (`,`) | `2450.3` (MB) | `2026-01-01` |
| Xela | CSV (`;`), latin-1 | `2,393` (GB, coma decimal) | `01/01/2026` |
| Escuintla | Excel | `"2.39 GB"` / `"850 MB"` / `"N/D"` | `2026-01` |

Además trae errores típicos: duplicados, consumos vacíos o negativos, nombres en mayúsculas o con espacios,
planes escritos de 10 formas (`PREPAGO`, `Pre-pago`, `pospago+`…) y teléfonos en varios formatos
(`5555-1234`, `+502 55551234`…).

## Flujo del pipeline

```
data/raw/ (3 sedes)
   │  1. EXTRAER     etl/extract.py   → une las 3 fuentes en columnas comunes
   ▼
   │  2. TRANSFORMAR etl/transform.py → normaliza nombres, teléfonos, planes, fechas y consumo (todo a MB)
   ▼                                   separa las filas inválidas con el motivo del rechazo
   │  3. VALIDAR     etl/quality.py   → reglas de calidad; si una falla, NO se carga nada
   ▼
   │  4. CARGAR      etl/load.py      → base de datos SQL en modelo estrella (sql/schema.sql)
   ▼
output/
   ├── consumo.db              base de datos SQLite
   ├── reporte_consumo.xlsx    resultados de las consultas SQL (fuente para Power BI)
   ├── reporte_calidad.md      reporte de calidad de datos
   └── rechazados.csv          filas rechazadas y su motivo
web/
   └── index.html              dashboard web (se publica en Vercel)
```

## Resultado de una ejecución

| Métrica | Valor |
|---|---|
| Filas leídas (3 sedes) | 1,612 |
| Filas rechazadas (consumo vacío o negativo) | 61 |
| Duplicados eliminados | 48 |
| Filas cargadas | 1,503 (93.2%) |
| Reglas de calidad cumplidas | 5 de 5 |

## Cómo ejecutarlo

Requiere Python 3.10 o superior.

```bash
pip install -r requirements.txt
python generar_datos.py   # crea los archivos de ejemplo de las 3 sedes en data/raw/
python pipeline.py        # ejecuta el ETL completo
python -m pytest          # pruebas de las reglas de limpieza
```

El dashboard (`web/index.html`) se genera en cada ejecución y es una página estática:
Vercel la publica con la configuración de `vercel.json`.

## Estructura

```
├── generar_datos.py        genera los datos de ejemplo "sucios"
├── pipeline.py             orquesta el ETL completo
├── etl/
│   ├── extract.py
│   ├── transform.py
│   ├── quality.py
│   ├── load.py
│   └── dashboard.py        genera el dashboard web
├── sql/
│   ├── schema.sql          modelo estrella (dimensiones + hechos)
│   └── consultas.sql       consultas de negocio que alimentan el Excel
├── docs/
│   ├── diccionario_datos.md
│   └── guia_power_bi.md
└── tests/
    └── test_transform.py
```

## Documentación

- [Diccionario de datos](docs/diccionario_datos.md): tablas, columnas, tipos y reglas.
- [Guía de Power BI](docs/guia_power_bi.md): cómo armar el dashboard con `reporte_consumo.xlsx`.

## Herramientas

Python (pandas) · SQL (SQLite, SQL estándar) · Excel · Power BI · pytest
