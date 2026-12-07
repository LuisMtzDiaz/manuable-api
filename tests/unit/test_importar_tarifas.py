import pytest
from decimal import Decimal
from datetime import date

from scripts.importar_tarifas import (
    normalizar_paqueteria,
    normalizar_zona,
    normalizar_peso,
    normalizar_precio,
    normalizar_dias_entrega,
    normalizar_fecha,
    validar_duplicados,
    validar_rangos_superpuestos,
    validar_precios_atipicos
)


# Paqueterías

@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("dhl", "DHL"),
        ("DHL Express", "DHL"),
        ("D.H.L.", "DHL"),
        ("Estafeta Mexicana", "Estafeta"),
        ("FEDEX", "FedEx"),
        ("Federal Express", "FedEx"),
        ("Fed Ex", "FedEx"),
        ("Red Pack", "Redpack")
    ]
)
def test_normalizar_paqueteria(valor, esperado):

    assert normalizar_paqueteria(valor) == esperado


def test_paqueteria_desconocida():

    with pytest.raises(ValueError):

        normalizar_paqueteria("Paquetería Rayo")


# Zonas

@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("Zona 1", 1),
        ("ZONA 3", 3),
        ("zona3", 3),
        ("Z3", 3),
        ("4", 4)
    ]
)
def test_normalizar_zona(valor, esperado):

    assert normalizar_zona(valor) == esperado


@pytest.mark.parametrize(
    "valor",
    ["Zona 7", "0", ""]
)
def test_zona_invalida(valor):

    with pytest.raises(ValueError):

        normalizar_zona(valor)


# Pesos

@pytest.mark.parametrize(
    "peso_min, peso_max, unidad, esperado",
    [
        (
            "0", "1", "kg",
            (Decimal("0.000"), Decimal("1.000"))
        ),
        (
            "1000", "3000", "g",
            (Decimal("1.000"), Decimal("3.000"))
        ),
        (
            "3", "5", "KG",
            (Decimal("3.000"), Decimal("5.000"))
        ),
        (
            "5", "10", "",
            (Decimal("5.000"), Decimal("10.000"))
        ),
        (
            "5000", "10000", "",
            (Decimal("5.000"), Decimal("10.000"))
        )
    ]
)
def test_normalizar_peso(
    peso_min,
    peso_max,
    unidad,
    esperado
):

    assert normalizar_peso(
        peso_min,
        peso_max,
        unidad
    ) == esperado


@pytest.mark.parametrize(
    "peso_min, peso_max, unidad",
    [
        ("-1", "3", "kg"),
        ("5", "3", "kg"),
        ("3", "3", "kg"),
        ("1", "3", "lb"),
        ("", "3", "kg"),
        ("2", "7", "")
    ]
)
def test_peso_invalido(
    peso_min,
    peso_max,
    unidad
):

    with pytest.raises(ValueError):

        normalizar_peso(
            peso_min,
            peso_max,
            unidad
        )


# Precios

@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("$1,137.24", Decimal("1137.24")),
        ("1391,04", Decimal("1391.04")),
        ("1341.36 MXN", Decimal("1341.36")),
        ("309.74", Decimal("309.74"))
    ]
)
def test_normalizar_precio(valor, esperado):

    assert normalizar_precio(valor) == esperado


@pytest.mark.parametrize(
    "valor",
    ["", "-100", "0", "abc"]
)
def test_precio_invalido(valor):

    with pytest.raises(ValueError):

        normalizar_precio(valor)


# Días de entrega

@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("3-5", (3, 5)),
        ("2-4", (2, 4)),
        ("5 días", (5, 5)),
        ("3", (3, 3))
    ]
)
def test_normalizar_dias_entrega(valor, esperado):

    assert normalizar_dias_entrega(valor) == esperado


@pytest.mark.parametrize(
    "valor",
    ["", "0", "5-2", "abc"]
)
def test_dias_entrega_invalidos(valor):

    with pytest.raises(ValueError):

        normalizar_dias_entrega(valor)


# Fechas

@pytest.mark.parametrize(
    "valor, esperado",
    [
        ("01/01/2026", date(2026, 1, 1)),
        ("2026-01-01", date(2026, 1, 1)),
        ("1-ene-2026", date(2026, 1, 1)),
        ("2026-03-01", date(2026, 3, 1))
    ]
)
def test_normalizar_fecha(valor, esperado):

    assert normalizar_fecha(valor) == esperado


@pytest.mark.parametrize(
    "valor",
    ["", "31/02/2026", "fecha incorrecta"]
)
def test_fecha_invalida(valor):

    with pytest.raises(ValueError):

        normalizar_fecha(valor)


def crear_tarifa(
    numero_fila,
    paqueteria="DHL",
    zona=1,
    peso_min="1",
    peso_max="3",
    precio="300",
    dias_entrega_min=2,
    dias_entrega_max=4,
    vigencia_desde=date(2026, 1, 1)
):

    return {
        "numero_fila": numero_fila,
        "datos_originales": {},
        "datos_normalizados": {
            "paqueteria": paqueteria,
            "zona": zona,
            "peso_min": Decimal(peso_min),
            "peso_max": Decimal(peso_max),
            "precio": Decimal(precio),
            "dias_entrega_min": dias_entrega_min,
            "dias_entrega_max": dias_entrega_max,
            "vigencia_desde": vigencia_desde
        }
    }



# Duplicados

def test_tarifas_duplicadas():

    tarifas = [
        crear_tarifa(2),
        crear_tarifa(3)
    ]

    validas, rechazadas = validar_duplicados(tarifas)

    assert len(validas) == 1
    assert len(rechazadas) == 1

    assert validas[0]["numero_fila"] == 2
    assert rechazadas[0]["numero_fila"] == 3

    assert "duplicada" in rechazadas[0]["motivo"]


def test_tarifas_con_precios_contradictorios():

    tarifas = [
        crear_tarifa(2, precio="300"),
        crear_tarifa(3, precio="500")
    ]

    validas, rechazadas = validar_duplicados(tarifas)

    assert len(validas) == 0
    assert len(rechazadas) == 2

    assert all(
        "contradictorias" in tarifa["motivo"]
        for tarifa in rechazadas
    )


def test_tarifas_con_dias_contradictorios():

    tarifas = [
        crear_tarifa(2, dias_entrega_max=4),
        crear_tarifa(3, dias_entrega_max=6)
    ]

    validas, rechazadas = validar_duplicados(tarifas)

    assert len(validas) == 0
    assert len(rechazadas) == 2


def test_tarifas_diferentes_paqueterias():

    tarifas = [
        crear_tarifa(2, paqueteria="DHL"),
        crear_tarifa(3, paqueteria="FedEx")
    ]

    validas, rechazadas = validar_duplicados(tarifas)

    assert len(validas) == 2
    assert len(rechazadas) == 0


def test_tarifas_diferentes_vigencias():

    tarifas = [
        crear_tarifa(
            2,
            vigencia_desde=date(2026, 1, 1)
        ),
        crear_tarifa(
            3,
            vigencia_desde=date(2026, 3, 1)
        )
    ]

    validas, rechazadas = validar_duplicados(tarifas)

    assert len(validas) == 2
    assert len(rechazadas) == 0


# Rangos superpuestos

def test_rangos_superpuestos():

    tarifas = [
        crear_tarifa(2, peso_min="0", peso_max="3"),
        crear_tarifa(3, peso_min="2", peso_max="5")
    ]

    validas, rechazadas = validar_rangos_superpuestos(
        tarifas
    )

    assert len(validas) == 0
    assert len(rechazadas) == 2

    assert all(
        "superpuesto" in tarifa["motivo"]
        for tarifa in rechazadas
    )


def test_rangos_contiguos():

    tarifas = [
        crear_tarifa(2, peso_min="0", peso_max="3"),
        crear_tarifa(3, peso_min="3", peso_max="5")
    ]

    validas, rechazadas = validar_rangos_superpuestos(
        tarifas
    )

    assert len(validas) == 2
    assert len(rechazadas) == 0


def test_rangos_separados():

    tarifas = [
        crear_tarifa(2, peso_min="0", peso_max="1"),
        crear_tarifa(3, peso_min="3", peso_max="5")
    ]

    validas, rechazadas = validar_rangos_superpuestos(
        tarifas
    )

    assert len(validas) == 2
    assert len(rechazadas) == 0


def test_rangos_superpuestos_diferentes_paqueterias():

    tarifas = [
        crear_tarifa(2, paqueteria="DHL"),
        crear_tarifa(3, paqueteria="FedEx")
    ]

    validas, rechazadas = validar_rangos_superpuestos(
        tarifas
    )

    assert len(validas) == 2
    assert len(rechazadas) == 0


def test_rangos_superpuestos_diferentes_zonas():

    tarifas = [
        crear_tarifa(2, zona=1),
        crear_tarifa(3, zona=2)
    ]

    validas, rechazadas = validar_rangos_superpuestos(
        tarifas
    )

    assert len(validas) == 2
    assert len(rechazadas) == 0


def test_rangos_superpuestos_diferentes_vigencias():

    tarifas = [
        crear_tarifa(
            2,
            vigencia_desde=date(2026, 1, 1)
        ),
        crear_tarifa(
            3,
            vigencia_desde=date(2026, 3, 1)
        )
    ]

    validas, rechazadas = validar_rangos_superpuestos(
        tarifas
    )

    assert len(validas) == 2
    assert len(rechazadas) == 0



# Precios atípicos

def test_precios_normales():

    tarifas = [
        crear_tarifa(2, precio="300"),
        crear_tarifa(3, precio="320"),
        crear_tarifa(4, precio="350")
    ]

    validas, rechazadas = validar_precios_atipicos(
        tarifas
    )

    assert len(validas) == 3
    assert len(rechazadas) == 0


def test_precio_atipico_alto():

    tarifas = [
        crear_tarifa(2, precio="300"),
        crear_tarifa(3, precio="320"),
        crear_tarifa(4, precio="350"),
        crear_tarifa(5, precio="10000")
    ]

    validas, rechazadas = validar_precios_atipicos(
        tarifas
    )

    assert len(validas) == 3
    assert len(rechazadas) == 1

    assert rechazadas[0]["numero_fila"] == 5
    assert "Precio atípico" in rechazadas[0]["motivo"]


def test_precio_atipico_bajo():

    tarifas = [
        crear_tarifa(2, precio="300"),
        crear_tarifa(3, precio="320"),
        crear_tarifa(4, precio="350"),
        crear_tarifa(5, precio="5")
    ]

    validas, rechazadas = validar_precios_atipicos(
        tarifas
    )

    assert len(validas) == 3
    assert len(rechazadas) == 1

    assert rechazadas[0]["numero_fila"] == 5


def test_precios_con_muestra_insuficiente():

    tarifas = [
        crear_tarifa(2, precio="300"),
        crear_tarifa(3, precio="10000")
    ]

    validas, rechazadas = validar_precios_atipicos(
        tarifas
    )

    assert len(validas) == 2
    assert len(rechazadas) == 0


def test_precios_diferentes_rangos_de_peso():

    tarifas = [
        crear_tarifa(2, precio="300"),
        crear_tarifa(3, precio="320"),
        crear_tarifa(4, precio="350"),
        crear_tarifa(
            5,
            peso_min="20",
            peso_max="30",
            precio="10000"
        )
    ]

    validas, rechazadas = validar_precios_atipicos(
        tarifas
    )

    assert len(validas) == 4
    assert len(rechazadas) == 0


def test_precios_diferentes_vigencias():

    tarifas = [
        crear_tarifa(2, precio="300"),
        crear_tarifa(3, precio="320"),
        crear_tarifa(4, precio="350"),
        crear_tarifa(
            5,
            precio="10000",
            vigencia_desde=date(2026, 3, 1)
        )
    ]

    validas, rechazadas = validar_precios_atipicos(
        tarifas
    )

    assert len(validas) == 4
    assert len(rechazadas) == 0