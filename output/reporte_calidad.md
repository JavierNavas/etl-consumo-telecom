# Reporte de calidad de datos

Generado: 2026-12-09 12:06

## Resumen

| Métrica | Valor |
|---|---|
| Filas leídas (3 sedes) | 1,612 |
| Filas rechazadas | 61 |
| Duplicados eliminados | 48 |
| Filas cargadas | 1,503 |
| % de filas aprovechadas | 93.2% |

## Filas leídas por sede

| Sede | Filas |
|---|---|
| Central | 744 |
| Escuintla | 372 |
| Xela | 496 |

## Motivos de rechazo

| Motivo | Filas |
|---|---|
| consumo vacío | 41 |
| consumo negativo | 20 |

El detalle de cada fila rechazada está en `output/rechazados.csv`.

## Reglas de calidad sobre los datos cargados

| Regla | Resultado |
|---|---|
| Sin valores nulos | ✅ Cumple |
| Sin duplicados (cliente + mes) | ✅ Cumple |
| Consumo mayor o igual a 0 | ✅ Cumple |
| Teléfonos de 8 dígitos | ✅ Cumple |
| Cada cliente pertenece a una sola sede | ✅ Cumple |
