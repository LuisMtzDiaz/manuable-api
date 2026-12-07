from datetime import datetime, timezone
from decimal import Decimal
from fastapi import Depends
from sqlalchemy.orm import Session
from configuration.database import get_db
from features.cotizaciones.models.cotizaciones_model import Cotizacion
from features.cotizaciones.models.opciones_cotizacion_model import OpcionCotizacion
from features.tarifas.models.tarifas_model import Tarifa
from sqlalchemy.orm import joinedload
from features.cotizaciones.models.cotizaciones_model import CotizacionHistorialDto
from features.cotizaciones.models.opciones_cotizacion_model import OpcionCotizacionDto

class CotizacionesRepository:

    def __init__(self, db: Session = Depends(get_db)):

        self.db = db

    def registrar_cotizacion(
        self,
        id_lead: int,
        id_zona: int | None,
        codigo_origen: str,
        codigo_destino: str,
        distancia_km: Decimal | None,
        peso_kg: Decimal
    ):

        fecha_actual = datetime.now(timezone.utc).replace(
            tzinfo=None
        )

        cotizacion = Cotizacion(
            id_lead=id_lead,
            id_zona=id_zona,
            codigo_origen=codigo_origen,
            codigo_destino=codigo_destino,
            distancia_km=distancia_km,
            peso_kg=peso_kg,
            activo=True,
            fecha_creacion=fecha_actual,
            creado_por="sys",
            fecha_modificacion=fecha_actual,
            modificado_por="sys"
        )

        self.db.add(cotizacion)
        self.db.flush()

        return cotizacion

    def registrar_opciones_cotizacion(
        self,
        id_cotizacion: int,
        tarifas: list[Tarifa]
    ):

        fecha_actual = datetime.now(timezone.utc).replace(
            tzinfo=None
        )

        opciones = []

        for tarifa in tarifas:

            opcion = OpcionCotizacion(
                id_cotizacion=id_cotizacion,
                id_paqueteria=tarifa.id_paqueteria,
                id_tarifa=tarifa.id_tarifa,
                precio_cotizado=tarifa.precio,
                dias_entrega_min=tarifa.dias_entrega_min,
                dias_entrega_max=tarifa.dias_entrega_max,
                activo=True,
                fecha_creacion=fecha_actual,
                creado_por="sys",
                fecha_modificacion=fecha_actual,
                modificado_por="sys"
            )

            opciones.append(opcion)

        self.db.add_all(opciones)
        self.db.flush()

        return opciones



    def get_cotizaciones_por_lead(
        self,
        id_lead: int
    ) -> list[CotizacionHistorialDto]:

        cotizaciones = self.db.query(Cotizacion).options(
            joinedload(Cotizacion.zona)
        ).filter(
            Cotizacion.id_lead == id_lead
        ).order_by(
            Cotizacion.fecha_creacion.desc()
        ).all()

        if not cotizaciones:
            return []

        ids_cotizaciones = [
            cotizacion.id_cotizacion
            for cotizacion in cotizaciones
        ]

        opciones = self.db.query(OpcionCotizacion).options(
            joinedload(OpcionCotizacion.paqueteria)
        ).filter(
            OpcionCotizacion.id_cotizacion.in_(ids_cotizaciones)
        ).order_by(
            OpcionCotizacion.precio_cotizado.asc()
        ).all()

        opciones_por_cotizacion = {}

        for opcion in opciones:

            opcion_dto = OpcionCotizacionDto(
                id_paqueteria=opcion.id_paqueteria,
                paqueteria=opcion.paqueteria.nombre,
                precio_cotizado=opcion.precio_cotizado,
                dias_entrega_min=opcion.dias_entrega_min,
                dias_entrega_max=opcion.dias_entrega_max
            )

            opciones_por_cotizacion.setdefault(
                opcion.id_cotizacion, []
            ).append(opcion_dto)

        resultado = []

        for cotizacion in cotizaciones:

            cotizacion_dto = CotizacionHistorialDto(
                id_cotizacion=cotizacion.id_cotizacion,
                codigo_origen=cotizacion.codigo_origen,
                codigo_destino=cotizacion.codigo_destino,
                peso_kg=cotizacion.peso_kg,
                distancia_km=cotizacion.distancia_km,
                id_zona=cotizacion.id_zona,
                zona=(
                    cotizacion.zona.nombre
                    if cotizacion.zona else None
                ),
                fecha_creacion=cotizacion.fecha_creacion,
                opciones=opciones_por_cotizacion.get(
                    cotizacion.id_cotizacion, []
                )
            )

            resultado.append(cotizacion_dto)

        return resultado