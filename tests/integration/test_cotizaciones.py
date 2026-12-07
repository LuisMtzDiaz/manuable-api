import pytest
from decimal import Decimal
from features.leads.models.leads_model import Lead
from features.cotizaciones.models.cotizaciones_model import Cotizacion
from features.cotizaciones.models.opciones_cotizacion_model import OpcionCotizacion
import features.cotizaciones.cotizaciones_service as cotizaciones_service


@pytest.fixture
def solicitud_cotizacion():

    return {
        "codigo_origen": "64000",
        "codigo_destino": "06000",
        "peso_kg": 2,
        "correo": "cliente@ejemplo.com"
    }


def test_cotizacion_exitosa(
    client,
    db_test,
    tarifas_test,
    zippopotam_test,
    solicitud_cotizacion
):

    respuesta = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert datos["id_cotizacion"] is not None
    assert datos["codigo_origen"] == "64000"
    assert datos["codigo_destino"] == "06000"

    assert Decimal(str(datos["peso_kg"])) == Decimal("2")

    assert Decimal(
        str(datos["distancia_km"])
    ) == Decimal("724.308")

    assert datos["zona"] == "Zona 3"

    opciones = datos["opciones"]

    assert len(opciones) == 3

    assert [
        opcion["paqueteria"]
        for opcion in opciones
    ] == [
        "Estafeta",
        "DHL",
        "FedEx"
    ]

    assert [
        Decimal(str(opcion["precio_cotizado"]))
        for opcion in opciones
    ] == [
        Decimal("300"),
        Decimal("350"),
        Decimal("400")
    ]

    assert [
        (
            opcion["dias_entrega_min"],
            opcion["dias_entrega_max"]
        )
        for opcion in opciones
    ] == [
        (3, 5),
        (2, 3),
        (2, 4)
    ]

    # Comprobar que se registró el lead

    lead = db_test.query(Lead).filter(
        Lead.correo == solicitud_cotizacion["correo"]
    ).one()

    # Comprobar que se registró la cotización

    cotizacion = db_test.query(Cotizacion).filter(
        Cotizacion.id_cotizacion == datos["id_cotizacion"]
    ).one()

    assert cotizacion.id_lead == lead.id_lead

    # Comprobar las opciones almacenadas

    opciones_bd = db_test.query(OpcionCotizacion).filter(
        OpcionCotizacion.id_cotizacion
        == cotizacion.id_cotizacion
    ).all()

    assert len(opciones_bd) == 3

    assert sorted([
        opcion.precio_cotizado
        for opcion in opciones_bd
    ]) == [
        Decimal("300"),
        Decimal("350"),
        Decimal("400")
    ]



def test_cotizacion_sin_tarifas(
    client,
    db_test,
    tarifas_test,
    zippopotam_test,
    solicitud_cotizacion
):

    solicitud_cotizacion["peso_kg"] = 1000

    respuesta = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert datos["zona"] == "Zona 3"
    assert datos["opciones"] == []

    cotizacion = db_test.query(Cotizacion).filter(
        Cotizacion.id_cotizacion == datos["id_cotizacion"]
    ).one()

    assert cotizacion.peso_kg == Decimal("1000")

    opciones = db_test.query(OpcionCotizacion).filter(
        OpcionCotizacion.id_cotizacion
        == cotizacion.id_cotizacion
    ).all()

    assert opciones == []



def test_cotizacion_codigo_postal_no_encontrado(
    client,
    db_test,
    tarifas_test,
    zippopotam_test,
    solicitud_cotizacion
):

    solicitud_cotizacion["codigo_destino"] = "00000"

    respuesta = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert datos["id_zona"] is None
    assert datos["zona"] is None
    assert datos["distancia_km"] is None
    assert datos["opciones"] == []

    cotizacion = db_test.query(Cotizacion).filter(
        Cotizacion.id_cotizacion == datos["id_cotizacion"]
    ).one()

    assert cotizacion.id_zona is None
    assert cotizacion.distancia_km is None
    assert cotizacion.codigo_destino == "00000"




def test_cotizacion_servicio_no_disponible(
    client,
    db_test,
    tarifas_test,
    monkeypatch,
    solicitud_cotizacion
):

    def servicio_no_disponible(codigo_postal):

        raise RuntimeError(
            "Servicio de códigos postales no disponible"
        )

    monkeypatch.setattr(
        cotizaciones_service,
        "obtener_coordenadas",
        servicio_no_disponible
    )

    respuesta = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert datos["zona"] is None
    assert datos["distancia_km"] is None
    assert datos["opciones"] == []

    cotizacion = db_test.query(Cotizacion).filter(
        Cotizacion.id_cotizacion == datos["id_cotizacion"]
    ).one()

    assert cotizacion.id_zona is None



def test_cotizaciones_mismo_lead(
    client,
    db_test,
    tarifas_test,
    zippopotam_test,
    solicitud_cotizacion
):

    respuesta_1 = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    respuesta_2 = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    assert respuesta_1.status_code == 200
    assert respuesta_2.status_code == 200

    resultado_1 = respuesta_1.json()
    resultado_2 = respuesta_2.json()

    assert resultado_1["success"] is True
    assert resultado_2["success"] is True

    assert (
        resultado_1["data"]["id_cotizacion"]
        != resultado_2["data"]["id_cotizacion"]
    )

    leads = db_test.query(Lead).filter(
        Lead.correo == solicitud_cotizacion["correo"]
    ).all()

    assert len(leads) == 1

    cotizaciones = db_test.query(Cotizacion).filter(
        Cotizacion.id_lead == leads[0].id_lead
    ).all()

    assert len(cotizaciones) == 2



def test_cotizacion_normalizar_datos(
    client,
    db_test,
    tarifas_test,
    zippopotam_test,
    solicitud_cotizacion
):

    solicitud_cotizacion["codigo_origen"] = " 64000 "
    solicitud_cotizacion["codigo_destino"] = " 06000 "
    solicitud_cotizacion["correo"] = " CLIENTE@EJEMPLO.COM "

    respuesta = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert datos["codigo_origen"] == "64000"
    assert datos["codigo_destino"] == "06000"

    assert len(datos["opciones"]) == 3

    lead = db_test.query(Lead).filter(
        Lead.correo == "cliente@ejemplo.com"
    ).one()

    assert lead.correo == "cliente@ejemplo.com"


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("codigo_origen", ""),
        ("codigo_origen", "123"),
        ("codigo_origen", "ABCDE"),
        ("codigo_destino", ""),
        ("codigo_destino", "123456"),
        ("codigo_destino", "ABCDE"),
        ("peso_kg", 0),
        ("peso_kg", -1),
        ("correo", ""),
        ("correo", "correo_invalido")
    ]
)
def test_cotizacion_datos_invalidos(
    client,
    db_test,
    tarifas_test,
    zippopotam_test,
    solicitud_cotizacion,
    campo,
    valor
):

    solicitud_cotizacion[campo] = valor

    total_leads_antes = db_test.query(Lead).count()

    total_cotizaciones_antes = db_test.query(
        Cotizacion
    ).count()

    respuesta = client.post(
        "/api/v1/cotizaciones",
        json=solicitud_cotizacion
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is False
    assert resultado["message"]
    assert resultado["data"] is None

    assert db_test.query(
        Lead
    ).count() == total_leads_antes

    assert db_test.query(
        Cotizacion
    ).count() == total_cotizaciones_antes




