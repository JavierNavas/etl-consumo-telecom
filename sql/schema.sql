-- Modelo estrella para el análisis de consumo de datos.
-- Dimensiones: sede, plan, cliente.  Hechos: consumo mensual por cliente.

CREATE TABLE dim_sede (
    sede_id   INTEGER PRIMARY KEY,
    nombre    TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_plan (
    plan_id   INTEGER PRIMARY KEY,
    nombre    TEXT NOT NULL UNIQUE
);

CREATE TABLE dim_cliente (
    cliente_id INTEGER PRIMARY KEY,
    nombre     TEXT NOT NULL,
    telefono   TEXT NOT NULL CHECK (length(telefono) = 8),
    sede_id    INTEGER NOT NULL REFERENCES dim_sede (sede_id),
    plan_id    INTEGER NOT NULL REFERENCES dim_plan (plan_id)
);

CREATE TABLE fact_consumo (
    cliente_id INTEGER NOT NULL REFERENCES dim_cliente (cliente_id),
    mes        DATE    NOT NULL,          -- primer día del mes
    consumo_mb REAL    NOT NULL CHECK (consumo_mb >= 0),
    PRIMARY KEY (cliente_id, mes)
);

CREATE INDEX ix_fact_consumo_mes ON fact_consumo (mes);
