-- Consultas de negocio. Cada bloque que empieza con el marcador de hoja se exporta
-- como una hoja del Excel output/reporte_consumo.xlsx (que luego se usa en Power BI).

-- hoja: datos_powerbi
-- Tabla plana con todo el detalle: es la que se conecta a Power BI.
SELECT f.mes,
       s.nombre                     AS sede,
       p.nombre                     AS plan,
       c.cliente_id,
       c.nombre                     AS cliente,
       ROUND(f.consumo_mb / 1024, 2) AS consumo_gb
FROM fact_consumo f
JOIN dim_cliente c ON c.cliente_id = f.cliente_id
JOIN dim_sede    s ON s.sede_id    = c.sede_id
JOIN dim_plan    p ON p.plan_id    = c.plan_id
ORDER BY f.mes, sede, c.cliente_id;

-- hoja: consumo_sede_mes
-- Consumo total y promedio por sede y mes.
SELECT s.nombre                               AS sede,
       f.mes,
       COUNT(DISTINCT f.cliente_id)           AS clientes,
       ROUND(SUM(f.consumo_mb) / 1024, 1)     AS consumo_total_gb,
       ROUND(AVG(f.consumo_mb) / 1024, 2)     AS consumo_promedio_gb
FROM fact_consumo f
JOIN dim_cliente c ON c.cliente_id = f.cliente_id
JOIN dim_sede    s ON s.sede_id    = c.sede_id
GROUP BY s.nombre, f.mes
ORDER BY s.nombre, f.mes;

-- hoja: consumo_plan
-- Consumo promedio mensual por plan.
SELECT p.nombre                           AS plan,
       COUNT(DISTINCT c.cliente_id)       AS clientes,
       ROUND(AVG(f.consumo_mb) / 1024, 2) AS consumo_promedio_gb
FROM fact_consumo f
JOIN dim_cliente c ON c.cliente_id = f.cliente_id
JOIN dim_plan    p ON p.plan_id    = c.plan_id
GROUP BY p.nombre
ORDER BY consumo_promedio_gb DESC;

-- hoja: top_clientes
-- Los 10 clientes con más consumo en el semestre.
SELECT c.cliente_id,
       c.nombre                           AS cliente,
       s.nombre                           AS sede,
       p.nombre                           AS plan,
       ROUND(SUM(f.consumo_mb) / 1024, 1) AS consumo_total_gb
FROM fact_consumo f
JOIN dim_cliente c ON c.cliente_id = f.cliente_id
JOIN dim_sede    s ON s.sede_id    = c.sede_id
JOIN dim_plan    p ON p.plan_id    = c.plan_id
GROUP BY c.cliente_id
ORDER BY consumo_total_gb DESC
LIMIT 10;
