# Guía: dashboard en Power BI

Fuente: `output/reporte_consumo.xlsx`, hoja **datos_powerbi**
(columnas: `mes`, `sede`, `plan`, `cliente_id`, `cliente`, `consumo_gb`).

## 1. Cargar los datos

1. Power BI Desktop → **Obtener datos** → **Libro de Excel** → `output/reporte_consumo.xlsx`.
2. Marca la hoja `datos_powerbi` → **Transformar datos**.
3. Revisa los tipos: `mes` = Fecha, `consumo_gb` = Número decimal → **Cerrar y aplicar**.

## 2. Medidas (DAX)

```DAX
Consumo total GB = SUM ( datos_powerbi[consumo_gb] )

Clientes = DISTINCTCOUNT ( datos_powerbi[cliente_id] )

Consumo promedio GB = DIVIDE ( [Consumo total GB], COUNTROWS ( datos_powerbi ) )
```

## 3. Visuales sugeridos

| Visual | Campos |
|---|---|
| Tarjetas | Consumo total GB · Clientes · Consumo promedio GB |
| Gráfico de líneas | Eje: `mes` · Valores: Consumo total GB · Leyenda: `sede` |
| Gráfico de barras | Eje: `plan` · Valores: Consumo promedio GB |
| Tabla | `cliente`, `sede`, `plan`, Consumo total GB (top 10 con filtro) |
| Segmentadores | `sede`, `plan` |

## 4. Actualizar

Cada vez que se ejecuta `python pipeline.py`, el Excel se regenera.
En Power BI, clic en **Actualizar** para ver los datos nuevos.
