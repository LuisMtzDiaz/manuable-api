import pytest
from utils.geografia import calcular_distancia


def test_distancia_mismo_punto():

    distancia = calcular_distancia(
        25.8512,
        -100.14,
        25.8512,
        -100.14
    )

    assert distancia == 0


def test_distancia_entre_dos_puntos():

    distancia = calcular_distancia(
        0,
        0,
        0,
        1
    )

    assert distancia == pytest.approx(
        111.195,
        abs=0.01
    )


def test_distancia_monterrey_ciudad_mexico():

    distancia = calcular_distancia(
        25.8512,
        -100.14,
        19.4007,
        -99.1573
    )

    assert distancia == pytest.approx(
        724.308,
        abs=0.01
    )


def test_distancia_simetrica():

    distancia_ida = calcular_distancia(
        25.8512,
        -100.14,
        19.4007,
        -99.1573
    )

    distancia_vuelta = calcular_distancia(
        19.4007,
        -99.1573,
        25.8512,
        -100.14
    )

    assert distancia_ida == pytest.approx(
        distancia_vuelta
    )