import os
import subprocess
from sqlalchemy import create_engine, text
from configuration.database import DATABASE_URL


def ejecutar_pruebas():

    nombre_bd = os.getenv(
        "DB_TEST_NAME",
        "manuable_test"
    )

    if (
        nombre_bd == DATABASE_URL.database
        or not nombre_bd.endswith("_test")
        or not nombre_bd.isidentifier()
    ):
        raise ValueError(
            "Nombre de base de datos de pruebas no permitido"
        )

    engine = create_engine(
        DATABASE_URL.set(database="postgres"),
        isolation_level="AUTOCOMMIT"
    )

    try:

        with engine.connect() as conexion:

            existe = conexion.execute(
                text(
                    "SELECT 1 FROM pg_database "
                    "WHERE datname = :nombre"
                ),
                {"nombre": nombre_bd}
            ).scalar()

            if not existe:

                conexion.execute(
                    text(f'CREATE DATABASE "{nombre_bd}"')
                )

                print("Base de datos de pruebas creada.")

            else:

                print("La base de datos de pruebas ya existe.")

    finally:

        engine.dispose()

    entorno = os.environ.copy()
    entorno["DB_NAME"] = nombre_bd

    subprocess.run(
        ["alembic", "upgrade", "head"],
        env=entorno,
        check=True
    )

    subprocess.run(
        ["pytest", "-q"],
        check=True
    )


if __name__ == "__main__":

    ejecutar_pruebas()