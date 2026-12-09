import pandas as pd
import pytest

from etl.transform import (consumo_a_mb, normalizar_fecha, normalizar_nombre, normalizar_plan,
                           normalizar_telefono, transformar)


@pytest.mark.parametrize("entrada, esperado", [
    ("5555-1234", "55551234"),
    ("+502 55551234", "55551234"),
    ("(502) 5555 1234", "55551234"),
    ("1234", None),
    (None, None),
])
def test_normalizar_telefono(entrada, esperado):
    assert normalizar_telefono(entrada) == esperado


@pytest.mark.parametrize("entrada, esperado", [
    (" prepago ", "Prepago"),
    ("Pre-pago", "Prepago"),
    ("POSPAGO BASICO", "Pospago Básico"),
    ("pospago+", "Pospago Plus"),
    ("empresarial", None),
])
def test_normalizar_plan(entrada, esperado):
    assert normalizar_plan(entrada) == esperado


@pytest.mark.parametrize("entrada, esperado", [
    ("850 MB", 850.0),
    ("1.5 GB", 1536.0),
    ("1,500 GB", 1536.0),
    ("N/D", None),
])
def test_consumo_a_mb(entrada, esperado):
    assert consumo_a_mb(entrada) == esperado


def test_fechas_de_las_tres_sedes_quedan_en_el_mismo_mes():
    esperado = pd.Timestamp("2026-03-01")
    assert normalizar_fecha("2026-03-01") == esperado
    assert normalizar_fecha("01/03/2026") == esperado
    assert normalizar_fecha("2026-03") == esperado


def test_nombre():
    assert normalizar_nombre("  ana   LÓPEZ ") == "Ana López"


def test_transformar_rechaza_y_elimina_duplicados():
    crudos = pd.DataFrame({
        "sede": ["Central"] * 4,
        "cliente_id": ["1", "1", "2", "3"],
        "nombre": ["ana", "ana", "luis", "eva"],
        "telefono": ["5555-1234", "5555-1234", "5555-9999", "123"],
        "plan": ["prepago"] * 4,
        "fecha": ["2026-01-01"] * 4,
        "consumo": ["100 MB", "100 MB", "-5 MB", "50 MB"],
    })
    limpios, rechazados = transformar(crudos)
    assert len(limpios) == 1                      # el duplicado de "ana" se elimina
    assert set(rechazados["motivo"]) == {"consumo negativo", "teléfono inválido"}
