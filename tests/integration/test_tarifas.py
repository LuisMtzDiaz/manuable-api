import pytest
from datetime import date
from decimal import Decimal
from features.tarifas.tarifas_repository import TarifasRepository
from features.tarifas.models.tarifas_model import Tarifa
from features.zonas.models.zonas_model import Zona


def test_obtener_tarifas_disponibles(
    db_test,
    tarifas_test
):

    repository = TarifasRepository(db_test)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 3"
    ).one()

    tarifas = repository.obtener_tarifas_disponibles(
        zona.id_zona,
        Decimal("2"),
        date(2026, 6, 1)
    )

    assert len(tarifas) == 3

    assert [
        tarifa.paqueteria.nombre
        for tarifa in tarifas
    ] == [
        "Estafeta",
        "DHL",
        "FedEx"
    ]

    assert [
        tarifa.precio
        for tarifa in tarifas
    ] == [
        Decimal("300"),
        Decimal("350"),
        Decimal("400")
    ]



@pytest.mark.parametrize(
    "peso, precio_esperado",
    [
        ("0.001", "200"),
        ("1", "200"),
        ("1.001", "350"),
        ("3", "350"),
        ("3.001", "500"),
        ("5", "500")
    ]
)
def test_limites_peso_tarifa(
    db_test,
    tarifas_test,
    peso,
    precio_esperado
):

    repository = TarifasRepository(db_test)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 3"
    ).one()

    tarifas = repository.obtener_tarifas_disponibles(
        zona.id_zona,
        Decimal(peso),
        date(2026, 6, 1)
    )

    tarifas_dhl = [
        tarifa
        for tarifa in tarifas
        if tarifa.paqueteria.nombre == "DHL"
    ]

    assert len(tarifas_dhl) == 1

    assert tarifas_dhl[0].precio == Decimal(
        precio_esperado
    )



def test_sin_tarifas_por_peso(
    db_test,
    tarifas_test
):

    repository = TarifasRepository(db_test)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 3"
    ).one()

    tarifas = repository.obtener_tarifas_disponibles(
        zona.id_zona,
        Decimal("1000"),
        date(2026, 6, 1)
    )

    assert tarifas == []


def test_sin_tarifas_por_zona(
    db_test,
    tarifas_test
):

    repository = TarifasRepository(db_test)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 1"
    ).one()

    tarifas = repository.obtener_tarifas_disponibles(
        zona.id_zona,
        Decimal("2"),
        date(2026, 6, 1)
    )

    assert tarifas == []



def test_tarifas_antes_de_vigencia(
    db_test,
    tarifas_test
):

    repository = TarifasRepository(db_test)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 3"
    ).one()

    tarifas = repository.obtener_tarifas_disponibles(
        zona.id_zona,
        Decimal("2"),
        date(2025, 12, 31)
    )

    assert tarifas == []


@pytest.mark.parametrize(
    "fecha_cotizacion, disponible",
    [
        (date(2025, 12, 31), False),
        (date(2026, 1, 1), True),
        (date(2026, 3, 31), True),
        (date(2026, 4, 1), False)
    ]
)
def test_limites_vigencia_tarifa(
    db_test,
    tarifas_test,
    fecha_cotizacion,
    disponible
):

    repository = TarifasRepository(db_test)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 3"
    ).one()

    tarifa = db_test.query(Tarifa).filter(
        Tarifa.id_zona == zona.id_zona,
        Tarifa.precio == Decimal("350")
    ).one()

    tarifa.vigencia_hasta = date(2026, 3, 31)

    id_tarifa = tarifa.id_tarifa

    db_test.commit()

    tarifas = repository.obtener_tarifas_disponibles(
        zona.id_zona,
        Decimal("2"),
        fecha_cotizacion
    )

    ids_tarifas = [
        resultado.id_tarifa
        for resultado in tarifas
    ]

    assert (id_tarifa in ids_tarifas) == disponible




def test_tarifa_inactiva(
    db_test,
    tarifas_test
):

    repository = TarifasRepository(db_test)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 3"
    ).one()

    tarifa = db_test.query(Tarifa).filter(
        Tarifa.id_zona == zona.id_zona,
        Tarifa.precio == Decimal("350")
    ).one()

    tarifa.activo = False

    db_test.commit()

    tarifas = repository.obtener_tarifas_disponibles(
        zona.id_zona,
        Decimal("2"),
        date(2026, 6, 1)
    )

    assert len(tarifas) == 2

    assert [
        resultado.paqueteria.nombre
        for resultado in tarifas
    ] == [
        "Estafeta",
        "FedEx"
    ]


@pytest.mark.parametrize(
    "peso",
    [
        Decimal("0"),
        Decimal("-1")
    ]
)
def test_peso_invalido(db_test, peso):

    repository = TarifasRepository(db_test)

    with pytest.raises(ValueError):

        repository.obtener_tarifas_disponibles(
            1,
            peso,
            date(2026, 6, 1)
        )