import pytest
from datetime import datetime
from features.cotizaciones.models.cotizaciones_model import Cotizacion



def test_consultar_leads_sin_autenticacion(client):

    respuesta = client.get("/api/v1/leads")

    assert respuesta.status_code == 401




def test_consultar_leads(
    client,
    headers_test,
    leads_test
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert len(datos) == 3

    assert {
        lead["correo"]
        for lead in datos
    } == {
        "cliente1@ejemplo.com",
        "cliente2@ejemplo.com",
        "empresa@ejemplo.com"
    }



def test_total_cotizaciones_por_lead(
    client,
    headers_test,
    leads_test
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    totales = {
        lead["correo"]: lead["total_cotizaciones"]
        for lead in datos
    }

    assert totales == {
        "cliente1@ejemplo.com": 2,
        "cliente2@ejemplo.com": 1,
        "empresa@ejemplo.com": 1
    }



def test_ultima_cotizacion_por_lead(
    client,
    db_test,
    headers_test,
    leads_test
):

    lead = leads_test["cliente1@ejemplo.com"]

    ultima_cotizacion = db_test.query(Cotizacion).filter(
        Cotizacion.id_lead == lead.id_lead
    ).order_by(
        Cotizacion.fecha_creacion.desc()
    ).first()

    assert ultima_cotizacion is not None

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test,
        params={
            "id_lead": lead.id_lead
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert len(datos) == 1

    fecha_respuesta = datetime.fromisoformat(
        datos[0]["ultima_cotizacion"]
    )

    assert fecha_respuesta == ultima_cotizacion.fecha_creacion





def test_filtrar_lead_por_id(
    client,
    headers_test,
    leads_test
):

    lead = leads_test["cliente1@ejemplo.com"]

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test,
        params={
            "id_lead": lead.id_lead
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert len(datos) == 1

    assert datos[0]["id_lead"] == lead.id_lead

    assert datos[0]["correo"] == lead.correo




@pytest.mark.parametrize(
    "correo, total_esperado",
    [
        ("cliente", 2),
        ("CLIENTE", 2),
        ("cliente1", 1),
        ("empresa", 1),
        ("inexistente", 0)
    ]
)
def test_filtrar_leads_por_correo(
    client,
    headers_test,
    leads_test,
    correo,
    total_esperado
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test,
        params={
            "correo": correo
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert len(datos) == total_esperado

    for lead in datos:

        assert correo.lower() in lead["correo"].lower()






@pytest.mark.parametrize(
    "activo, total_esperado",
    [
        (True, 2),
        (False, 1)
    ]
)
def test_filtrar_leads_por_estado(
    client,
    headers_test,
    leads_test,
    activo,
    total_esperado
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test,
        params={
            "activo": activo
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert len(datos) == total_esperado

    for lead in datos:

        assert lead["activo"] == activo






def test_filtrar_leads_combinados(
    client,
    headers_test,
    leads_test
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test,
        params={
            "correo": "cliente1",
            "activo": True
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert len(datos) == 1

    assert datos[0]["correo"] == "cliente1@ejemplo.com"

    assert datos[0]["activo"] is True




def test_consultar_lead_inexistente(
    client,
    headers_test,
    leads_test
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test,
        params={
            "id_lead": 999999
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    assert resultado["data"] == []




def test_consultar_leads_sin_registros(
    client,
    headers_test
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    assert resultado["data"] == []



@pytest.mark.parametrize(
    "id_lead",
    [
        0,
        -1
    ]
)
def test_filtrar_lead_id_invalido(
    client,
    headers_test,
    id_lead
):

    respuesta = client.get(
        "/api/v1/leads",
        headers=headers_test,
        params={
            "id_lead": id_lead
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is False

    assert resultado["message"]

    assert resultado["data"] is None




def test_consultar_leads_token_invalido(client):

    respuesta = client.get(
        "/api/v1/leads",
        headers={
            "Authorization": "Bearer token-invalido"
        }
    )

    assert respuesta.status_code == 401




def test_consultar_cotizaciones_por_lead(
    client,
    db_test,
    headers_test,
    leads_test
):

    lead = leads_test["cliente1@ejemplo.com"]

    respuesta = client.get(
        f"/api/v1/leads/{lead.id_lead}/cotizaciones",
        headers=headers_test
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    datos = resultado["data"]

    assert len(datos) == 2

    cotizaciones = db_test.query(Cotizacion).filter(
        Cotizacion.id_lead == lead.id_lead
    ).order_by(
        Cotizacion.fecha_creacion.desc()
    ).all()

    assert [
        dato["id_cotizacion"] for dato in datos
    ] == [
        cotizacion.id_cotizacion
        for cotizacion in cotizaciones
    ]

    for cotizacion in datos:

        assert cotizacion["codigo_origen"] == "64000"
        assert cotizacion["codigo_destino"] == "06000"
        assert cotizacion["zona"] == "Zona 3"
        assert float(cotizacion["peso_kg"]) == 2
        assert cotizacion["fecha_creacion"]

        opciones = {
            opcion["paqueteria"]: float(
                opcion["precio_cotizado"]
            )
            for opcion in cotizacion["opciones"]
        }

        assert opciones == {
            "Estafeta": 300.0,
            "DHL": 350.0,
            "FedEx": 400.0
        }




def test_consultar_cotizacion_sin_opciones(
    client,
    headers_test,
    leads_test
):

    lead = leads_test["cliente1@ejemplo.com"]

    respuesta = client.post(
        "/api/v1/cotizaciones",
        json={
            "codigo_origen": "64000",
            "codigo_destino": "06000",
            "peso_kg": 1000,
            "correo": lead.correo
        }
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["success"] is True

    id_cotizacion = respuesta.json()["data"]["id_cotizacion"]

    respuesta = client.get(
        f"/api/v1/leads/{lead.id_lead}/cotizaciones",
        headers=headers_test
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True
    assert len(resultado["data"]) == 3

    cotizacion = next(
        dato for dato in resultado["data"]
        if dato["id_cotizacion"] == id_cotizacion
    )

    assert cotizacion["opciones"] == []



def test_consultar_historial_lead_inexistente(
    client,
    headers_test
):

    respuesta = client.get(
        "/api/v1/leads/999999/cotizaciones",
        headers=headers_test
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True
    assert resultado["data"] == []


@pytest.mark.parametrize(
    "id_lead",
    [0, -1]
)
def test_consultar_historial_id_invalido(
    client,
    headers_test,
    id_lead
):

    respuesta = client.get(
        f"/api/v1/leads/{id_lead}/cotizaciones",
        headers=headers_test
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is False
    assert resultado["message"]
    assert resultado["data"] is None


def test_consultar_historial_sin_autenticacion(client):

    respuesta = client.get(
        "/api/v1/leads/1/cotizaciones"
    )

    assert respuesta.status_code == 401


