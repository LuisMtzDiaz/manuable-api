from datetime import datetime, timezone
from configuration.database import SessionLocal
from features.tipos_servicios.models.tipos_servicios_model import TipoServicio
from features.zonas.models.zonas_model import Zona
from features.paqueterias.models.paqueterias_model import Paqueteria
from features.roles.models.roles_model import Rol

def cargar_tipos_servicios(db):

    tipos_servicios = [
        "Aéreo",
        "Terrestre"
    ]

    for nombre in tipos_servicios:

        existente = db.query(TipoServicio).filter(
            TipoServicio.nombre == nombre
        ).first()

        if existente is not None:
            continue

        fecha_actual = datetime.now(timezone.utc).replace(tzinfo=None)

        tipo_servicio = TipoServicio(
            activo=True,
            fecha_modificacion=fecha_actual,
            modificado_por="sys",
            nombre=nombre,
            fecha_creacion=fecha_actual,
            creado_por="sys"
        )

        db.add(tipo_servicio)

        print(f"Tipo de servicio agregado: {nombre}")


def cargar_zonas(db):

    zonas = [
        ("Zona 1", 0, 100),
        ("Zona 2", 100, 500),
        ("Zona 3", 500, 1000),
        ("Zona 4", 1000, None)
    ]

    for nombre, distancia_min, distancia_max in zonas:

        existente = db.query(Zona).filter(
            Zona.nombre == nombre
        ).first()

        if existente is not None:
            continue

        fecha_actual = datetime.now(timezone.utc).replace(tzinfo=None)

        zona = Zona(
            activo=True,
            fecha_modificacion=fecha_actual,
            modificado_por="sys",
            nombre=nombre,
            distancia_min_km=distancia_min,
            distancia_max_km=distancia_max,
            fecha_creacion=fecha_actual,
            creado_por="sys"
        )

        db.add(zona)

        print(f"Zona agregada: {nombre}")

def cargar_paqueterias(db):

    paqueterias = [
        ("CARR-01", "DHL", "Aéreo", True),
        ("CARR-02", "Estafeta", "Terrestre", True),
        ("CARR-03", "FedEx", "Aéreo", True),
        ("CARR-04", "Redpack", "Terrestre", False)
    ]

    for codigo, nombre, tipo_servicio, activo in paqueterias:

        existente = db.query(Paqueteria).filter(
            Paqueteria.codigo == codigo
        ).first()

        if existente is not None:
            continue

        tipo = db.query(TipoServicio).filter(
            TipoServicio.nombre == tipo_servicio
        ).first()

        if tipo is None:
            raise ValueError(f"Tipo de servicio inexistente: {tipo_servicio}")

        fecha_actual = datetime.now(timezone.utc).replace(tzinfo=None)

        paqueteria = Paqueteria(
            activo=activo,
            fecha_modificacion=fecha_actual,
            modificado_por="sys",
            nombre=nombre,
            codigo=codigo,
            id_tipo_servicio=tipo.id_tipo_servicio,
            fecha_creacion=fecha_actual,
            creado_por="sys"
        )

        db.add(paqueteria)

        print(f"Paquetería agregada: {nombre}")


def cargar_catalogos():

    db = SessionLocal()

    try:

        cargar_tipos_servicios(db)
        cargar_zonas(db)
        cargar_roles(db)

        db.flush()

        cargar_paqueterias(db)

        db.commit()

        print("Catálogos cargados correctamente.")

    except Exception:

        db.rollback()
        print("Error al cargar los catálogos.")
        raise

    finally:

        db.close()


def cargar_roles(db):

    roles = [
        "Administrador"
    ]

    for nombre in roles:

        rol = db.query(Rol).filter(
            Rol.nombre == nombre
        ).one_or_none()

        if rol is not None:
            continue

        fecha_actual = datetime.now(
            timezone.utc
        ).replace(tzinfo=None)

        rol = Rol(
            activo=True,
            nombre=nombre,
            fecha_modificacion=fecha_actual,
            modificado_por="sys",
            fecha_creacion=fecha_actual,
            creado_por="sys"
        )

        db.add(rol)

if __name__ == "__main__":
    cargar_catalogos()