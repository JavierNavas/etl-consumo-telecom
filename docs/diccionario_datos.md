# Diccionario de datos

Base de datos: `output/consumo.db` (SQLite). Modelo estrella: 3 dimensiones y 1 tabla de hechos.

```
dim_sede ──┐
           ├── dim_cliente ── fact_consumo
dim_plan ──┘
```

## dim_sede

| Columna | Tipo | Reglas | Descripción |
|---|---|---|---|
| sede_id | INTEGER | PK | Identificador de la sede |
| nombre | TEXT | Único, obligatorio | Central, Xela o Escuintla |

## dim_plan

| Columna | Tipo | Reglas | Descripción |
|---|---|---|---|
| plan_id | INTEGER | PK | Identificador del plan |
| nombre | TEXT | Único, obligatorio | Prepago, Pospago Básico o Pospago Plus |

## dim_cliente

| Columna | Tipo | Reglas | Descripción |
|---|---|---|---|
| cliente_id | INTEGER | PK | Código del cliente en su sede |
| nombre | TEXT | Obligatorio, formato Título | Nombre del cliente |
| telefono | TEXT | Exactamente 8 dígitos, sin +502 | Teléfono del cliente |
| sede_id | INTEGER | FK → dim_sede | Sede a la que pertenece |
| plan_id | INTEGER | FK → dim_plan | Plan del mes más reciente |

## fact_consumo

| Columna | Tipo | Reglas | Descripción |
|---|---|---|---|
| cliente_id | INTEGER | PK, FK → dim_cliente | Cliente |
| mes | DATE | PK, primer día del mes | Mes del consumo |
| consumo_mb | REAL | Mayor o igual a 0 | Datos consumidos en el mes, en MB |

## Reglas de limpieza (origen → destino)

| Campo | Ejemplos de origen | Resultado |
|---|---|---|
| Nombre | `"  ANA LÓPEZ "`, `"ana lópez"` | `Ana López` |
| Teléfono | `5555-1234`, `+502 55551234`, `(502) 5555 1234` | `55551234` |
| Plan | `PREPAGO`, `Pre-pago`, ` prepago ` | `Prepago` |
| Plan | `POSPAGO BASICO`, `pospago basico` | `Pospago Básico` |
| Plan | `POSPAGO PLUS`, `pospago+` | `Pospago Plus` |
| Fecha | `2026-03-01`, `01/03/2026`, `2026-03` | `2026-03-01` |
| Consumo | `850 MB`, `1.5 GB`, `1,500 GB` | `850.0`, `1536.0`, `1536.0` (MB) |

## Motivos de rechazo

Una fila se rechaza (y queda en `output/rechazados.csv`) si tiene: cliente_id inválido, teléfono inválido,
plan desconocido, fecha inválida, consumo vacío o consumo negativo. Los duplicados (mismo cliente y mes)
se eliminan y se conserva solo el primero.
