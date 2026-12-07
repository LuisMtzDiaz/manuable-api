import pytest
from features.zonas.zonas_repository import ZonasRepository


@pytest.mark.parametrize(
    "distancia, zona_esperada",
    [
        (0, "Zona 1"),
        (50, "Zona 1"),
        (100, "Zona 1"),
        (100.001, "Zona 2"),
        (250, "Zona 2"),
        (500, "Zona 2"),
        (500.001, "Zona 3"),
        (750, "Zona 3"),
        (1000, "Zona 3"),
        (1000.001, "Zona 4"),
        (1500, "Zona 4")
    ]
)
def test_obtener_zona_por_distancia(
    db_test,
    catalogos_test,
    distancia,
    zona_esperada
):

    repository = ZonasRepository(db_test)

    zona = repository.obtener_zona_por_distancia(
        distancia
    )

    assert zona is not None
    assert zona.nombre == zona_esperada


def test_distancia_negativa(db_test):

    repository = ZonasRepository(db_test)

    with pytest.raises(ValueError):

        repository.obtener_zona_por_distancia(-10)


def test_zona_inactiva(db_test, catalogos_test):

    repository = ZonasRepository(db_test)

    zona = repository.obtener_zona_por_distancia(50)

    assert zona is not None

    zona.activo = False

    db_test.commit()

    resultado = repository.obtener_zona_por_distancia(50)

    assert resultado is None