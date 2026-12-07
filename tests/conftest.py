import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient
from configuration.database import DATABASE_URL, get_db
from main import app
from datetime import datetime, timezone, date
from decimal import Decimal
from scripts.cargar_catalogos import (cargar_tipos_servicios,cargar_zonas,cargar_paqueterias,cargar_roles)
from features.paqueterias.models.paqueterias_model import Paqueteria
from features.zonas.models.zonas_model import Zona
from features.tarifas.models.tarifas_model import Tarifa
import features.cotizaciones.cotizaciones_service as cotizaciones_service
from configuration.security import generar_hash_contrasena
from features.usuarios.models.usuarios_model import Usuario
from features.roles.models.roles_model import Rol
from features.leads.models.leads_model import Lead
from features.cotizaciones.models.cotizaciones_model import Cotizacion

@pytest.fixture(scope="session")
def engine_test():

    nombre_bd = os.getenv(
        "DB_TEST_NAME",
        "manuable_test"
    )

    if nombre_bd == DATABASE_URL.database:
        raise RuntimeError(
            "La base de datos de pruebas no puede ser "
            "la misma que la base de datos de desarrollo"
        )

    if not nombre_bd.endswith("_test"):
        raise RuntimeError(
            "La base de datos de pruebas debe terminar en _test"
        )

    database_url_test = DATABASE_URL.set(
        database=nombre_bd
    )

    engine = create_engine(
        database_url_test,
        pool_pre_ping=True
    )

    try:
        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def db_test(engine_test):

    conexion = engine_test.connect()

    transaccion = conexion.begin()

    db = Session(
        bind=conexion,
        autoflush=False,
        join_transaction_mode="create_savepoint"
    )

    try:
        yield db

    finally:
        db.close()
        transaccion.rollback()
        conexion.close()


@pytest.fixture
def client(db_test):

    def override_get_db():

        yield db_test

    app.dependency_overrides[get_db] = override_get_db

    try:

        with TestClient(app) as cliente:
            yield cliente

    finally:

        app.dependency_overrides.pop(get_db, None)





@pytest.fixture
def catalogos_test(db_test):

    cargar_tipos_servicios(db_test)

    cargar_zonas(db_test)

    db_test.flush()

    cargar_paqueterias(db_test)

    cargar_roles(db_test)

    db_test.commit()



@pytest.fixture
def tarifas_test(db_test, catalogos_test):

    fecha_actual = datetime.now(
        timezone.utc
    ).replace(tzinfo=None)

    zona = db_test.query(Zona).filter(
        Zona.nombre == "Zona 3"
    ).one()

    datos_tarifas = [
        ("DHL", "0", "1", "200", 1, 2),
        ("DHL", "1", "3", "350", 2, 3),
        ("DHL", "3", "5", "500", 2, 3),
        ("FedEx", "1", "3", "400", 2, 4),
        ("Estafeta", "1", "3", "300", 3, 5),
        ("Redpack", "1", "3", "250", 4, 6)
    ]

    for datos in datos_tarifas:

        nombre, peso_min, peso_max, precio, dias_min, dias_max = datos

        paqueteria = db_test.query(Paqueteria).filter(
            Paqueteria.nombre == nombre
        ).one()

        tarifa = Tarifa(
            id_paqueteria=paqueteria.id_paqueteria,
            id_zona=zona.id_zona,
            peso_min=Decimal(peso_min),
            peso_max=Decimal(peso_max),
            precio=Decimal(precio),
            dias_entrega_min=dias_min,
            dias_entrega_max=dias_max,
            vigencia_desde=date(2026, 1, 1),
            vigencia_hasta=None,
            activo=True,
            fecha_creacion=fecha_actual,
            fecha_modificacion=fecha_actual,
            creado_por="test",
            modificado_por="test"
        )

        db_test.add(tarifa)

    db_test.commit()




@pytest.fixture
def zippopotam_test(monkeypatch):

    coordenadas = {
        "64000": {
            "latitud": 25.8512,
            "longitud": -100.14
        },
        "06000": {
            "latitud": 19.4007,
            "longitud": -99.1573
        }
    }

    def obtener_coordenadas_test(codigo_postal):

        return coordenadas.get(codigo_postal.strip())

    monkeypatch.setattr(
        cotizaciones_service,
        "obtener_coordenadas",
        obtener_coordenadas_test
    )



@pytest.fixture
def usuario_test(db_test, catalogos_test):

    fecha_actual = datetime.now(
        timezone.utc
    ).replace(tzinfo=None)

    rol = db_test.query(Rol).filter(
        Rol.nombre == "Administrador"
    ).one()

    usuario = Usuario(
        nombre="Administrador de prueba",
        correo="admin@ejemplo.com",
        contrasena=generar_hash_contrasena("Prueba123"),
        id_rol=rol.id_rol,
        ultimo_acceso=None,
        activo=True,
        fecha_creacion=fecha_actual,
        fecha_modificacion=fecha_actual,
        creado_por="test",
        modificado_por="test"
    )

    db_test.add(usuario)

    db_test.commit()

    return usuario


@pytest.fixture
def sesion_test(client, usuario_test):

    respuesta = client.post(
        "/api/v1/auth/login",
        json={
            "correo": usuario_test.correo,
            "contrasena": "Prueba123"
        }
    )

    assert respuesta.status_code == 200

    resultado = respuesta.json()

    assert resultado["success"] is True

    return resultado["data"]


@pytest.fixture
def headers_test(sesion_test):

    return {
        "Authorization": (
            f"Bearer {sesion_test['access_token']}"
        )
    }



@pytest.fixture
def leads_test(
    client,
    db_test,
    tarifas_test,
    zippopotam_test
):

    correos = [
        "cliente1@ejemplo.com",
        "cliente1@ejemplo.com",
        "cliente2@ejemplo.com",
        "empresa@ejemplo.com"
    ]

    for correo in correos:

        respuesta = client.post(
            "/api/v1/cotizaciones",
            json={
                "codigo_origen": "64000",
                "codigo_destino": "06000",
                "peso_kg": 2,
                "correo": correo
            }
        )

        assert respuesta.status_code == 200
        assert respuesta.json()["success"] is True

    leads = db_test.query(Lead).filter(
        Lead.correo.in_(correos)
    ).all()

    resultado = {
        lead.correo: lead
        for lead in leads
    }

    resultado["empresa@ejemplo.com"].activo = False

    db_test.commit()

    return resultado