from datetime import datetime, timezone
from sqlalchemy import text
from sqlalchemy.orm import Session
from features.leads.models.leads_model import Lead


def test_conexion_base_datos(db_test):

    resultado = db_test.execute(
        text("SELECT current_database()")
    ).scalar_one()

    assert resultado == "manuable_test"


def test_conexion_postgresql(db_test):

    resultado = db_test.execute(
        text("SELECT 1")
    ).scalar_one()

    assert resultado == 1


def test_tablas_base_datos(db_test):

    resultado = db_test.execute(
        text("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
        """)
    ).scalars().all()

    tablas_esperadas = {
        "alembic_version",
        "cotizaciones",
        "leads",
        "opciones_cotizacion",
        "paqueterias",
        "roles",
        "tarifas",
        "tipos_servicios",
        "tokens_usuarios",
        "usuarios",
        "zonas"
    }

    assert tablas_esperadas.issubset(
        set(resultado)
    )


def test_insertar_lead_con_commit(db_test):

    correo = "aislamiento@ejemplo.com"

    fecha_actual = datetime.now(
        timezone.utc
    ).replace(tzinfo=None)

    lead = Lead(
        correo=correo,
        activo=True,
        fecha_creacion=fecha_actual,
        fecha_modificacion=fecha_actual,
        creado_por="test",
        modificado_por="test"
    )

    db_test.add(lead)
    db_test.commit()

    resultado = db_test.query(Lead).filter(
        Lead.correo == correo
    ).one_or_none()

    assert resultado is not None
    assert resultado.id_lead is not None
    assert resultado.correo == correo

    with Session(bind=db_test.get_bind().engine) as otra_db:

        resultado_externo = otra_db.query(Lead).filter(
            Lead.correo == correo
        ).one_or_none()

        assert resultado_externo is None


def test_rollback_transaccion_externa(engine_test):

    correo = "rollback@ejemplo.com"

    fecha_actual = datetime.now(
        timezone.utc
    ).replace(tzinfo=None)

    with engine_test.connect() as conexion:

        transaccion = conexion.begin()

        try:

            with Session(
                bind=conexion,
                join_transaction_mode="create_savepoint"
            ) as db:

                lead = Lead(
                    correo=correo,
                    activo=True,
                    fecha_creacion=fecha_actual,
                    fecha_modificacion=fecha_actual,
                    creado_por="test",
                    modificado_por="test"
                )

                db.add(lead)
                db.commit()

                resultado = db.query(Lead).filter(
                    Lead.correo == correo
                ).one_or_none()

                assert resultado is not None

        finally:

            transaccion.rollback()

    with Session(bind=engine_test) as db:

        resultado = db.query(Lead).filter(
            Lead.correo == correo
        ).one_or_none()

        assert resultado is None