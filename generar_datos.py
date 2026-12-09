"""Genera datos de ejemplo "sucios" de 3 sedes de una empresa de telecomunicaciones.

Cada sede entrega sus datos en un formato distinto (como pasa en la vida real):
  - Sede Central:   CSV separado por comas, consumo en MB, fechas ISO.
  - Sede Xela:      CSV separado por punto y coma, consumo en GB con coma decimal, fechas dd/mm/aaaa.
  - Sede Escuintla: Excel, consumo como texto ("1.5 GB", "850 MB"), mes como "2026-01".

Además se agregan errores a propósito: duplicados, nulos, valores negativos,
nombres de plan inconsistentes y teléfonos con formatos distintos.

Uso:  python generar_datos.py
"""
import random
from pathlib import Path

import pandas as pd

random.seed(42)
RAW = Path(__file__).parent / "data" / "raw"

NOMBRES = ["Ana", "Luis", "María", "José", "Carlos", "Sofía", "Pedro", "Lucía", "Jorge", "Elena",
           "Diego", "Carmen", "Raúl", "Paola", "Andrés", "Gabriela", "Mario", "Andrea", "Óscar", "Valeria"]
APELLIDOS = ["López", "García", "Pérez", "Morales", "Hernández", "Castillo", "Ramírez", "Méndez",
             "Juárez", "Cifuentes", "Barrios", "Orellana", "Estrada", "Rodas", "Monterroso"]
PLANES = {"Prepago": 3_000, "Pospago Básico": 8_000, "Pospago Plus": 20_000}  # consumo medio en MB
VARIANTES_PLAN = {
    "Prepago": ["Prepago", "PREPAGO", " prepago ", "Pre-pago"],
    "Pospago Básico": ["Pospago Básico", "POSPAGO BASICO", "pospago basico"],
    "Pospago Plus": ["Pospago Plus", "POSPAGO PLUS", "pospago+"],
}
MESES = pd.date_range("2026-01-01", "2026-06-01", freq="MS")


def telefono_sucio(numero: str) -> str:
    formatos = [numero, f"{numero[:4]}-{numero[4:]}", f"+502 {numero}", f"(502) {numero[:4]} {numero[4:]}"]
    return random.choice(formatos)


def nombre_sucio(nombre: str) -> str:
    return random.choice([nombre, nombre.upper(), nombre.lower(), f"  {nombre} "])


NOMBRES_USADOS: set[str] = set()


def nombre_unico() -> str:
    """Nombre + uno o dos apellidos, sin repetir entre clientes."""
    while True:
        nombre = f"{random.choice(NOMBRES)} {random.choice(APELLIDOS)}"
        if nombre in NOMBRES_USADOS:
            nombre += f" {random.choice(APELLIDOS)}"
        if nombre not in NOMBRES_USADOS:
            NOMBRES_USADOS.add(nombre)
            return nombre


def generar_clientes(n: int, id_inicio: int) -> list[dict]:
    clientes = []
    for i in range(n):
        plan = random.choice(list(PLANES))
        clientes.append({
            "id": id_inicio + i,
            "nombre": nombre_unico(),
            "telefono": str(random.randint(30_000_000, 59_999_999)),
            "plan": plan,
        })
    return clientes


def generar_consumos(clientes: list[dict]) -> list[dict]:
    """Consumo mensual por cliente, con perfiles realistas:
    - ~12% usa mucho más de lo normal para su plan (candidatos a subir de plan),
    - ~6% deja de usar el servicio en el último mes (posible cliente que se va),
    - el resto consume cerca del promedio de su plan, con una leve tendencia al alza."""
    filas = []
    for c in clientes:
        perfil = random.random()
        intensidad = random.uniform(2.6, 3.4) if perfil < 0.12 else random.uniform(0.7, 1.3)
        se_va = 0.12 <= perfil < 0.18
        for i, mes in enumerate(MESES):
            base = PLANES[c["plan"]] * intensidad * (1 + 0.02 * i)
            if se_va and i == len(MESES) - 1:
                base *= random.uniform(0.15, 0.45)
            consumo_mb = max(0, random.gauss(base, base * 0.15))
            filas.append({**c, "mes": mes, "consumo_mb": round(consumo_mb, 1)})
    return filas


def ensuciar(filas: list[dict]) -> list[dict]:
    """Agrega errores típicos: nulos, negativos y duplicados."""
    filas = [dict(f) for f in filas]
    for f in random.sample(filas, k=len(filas) // 40):
        f["consumo_mb"] = None
    for f in random.sample(filas, k=len(filas) // 80):
        f["consumo_mb"] = -abs(f["consumo_mb"] or 100)
    filas += [dict(f) for f in random.sample(filas, k=len(filas) // 30)]  # duplicados
    random.shuffle(filas)
    return filas


def sede_central(filas):
    return pd.DataFrame([{
        "cliente_id": f["id"],
        "nombre": nombre_sucio(f["nombre"]),
        "telefono": telefono_sucio(f["telefono"]),
        "plan": random.choice(VARIANTES_PLAN[f["plan"]]),
        "fecha": f["mes"].strftime("%Y-%m-%d"),
        "consumo_mb": f["consumo_mb"],
    } for f in filas])


def sede_xela(filas):
    def gb(mb):
        return "" if mb is None else f"{mb / 1024:.3f}".replace(".", ",")
    return pd.DataFrame([{
        "ID_CLIENTE": f["id"],
        "NOMBRE_CLIENTE": nombre_sucio(f["nombre"]),
        "TEL": telefono_sucio(f["telefono"]),
        "PLAN": random.choice(VARIANTES_PLAN[f["plan"]]),
        "FECHA": f["mes"].strftime("%d/%m/%Y"),
        "CONSUMO_GB": gb(f["consumo_mb"]),
    } for f in filas])


def sede_escuintla(filas):
    def texto(mb):
        if mb is None:
            return "N/D"
        return f"{mb / 1024:.2f} GB" if abs(mb) >= 1024 else f"{mb:.0f} MB"
    return pd.DataFrame([{
        "Cliente": f["id"],
        "Nombre": nombre_sucio(f["nombre"]),
        "Teléfono": telefono_sucio(f["telefono"]),
        "Plan": random.choice(VARIANTES_PLAN[f["plan"]]),
        "Mes": f["mes"].strftime("%Y-%m"),
        "Consumo": texto(f["consumo_mb"]),
    } for f in filas])


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    central = ensuciar(generar_consumos(generar_clientes(120, 1000)))
    xela = ensuciar(generar_consumos(generar_clientes(80, 2000)))
    escuintla = ensuciar(generar_consumos(generar_clientes(60, 3000)))

    sede_central(central).to_csv(RAW / "sede_central.csv", index=False, encoding="utf-8")
    sede_xela(xela).to_csv(RAW / "sede_xela.csv", index=False, sep=";", encoding="latin-1")
    sede_escuintla(escuintla).to_excel(RAW / "sede_escuintla.xlsx", index=False)
    print(f"Datos generados en {RAW}")


if __name__ == "__main__":
    main()
