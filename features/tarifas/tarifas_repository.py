from datetime import date
from decimal import Decimal
from fastapi import Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session
from configuration.database import get_db
from features.tarifas.models.tarifas_model import Tarifa
from features.paqueterias.models.paqueterias_model import Paqueteria


class TarifasRepository:

    def __init__(self, db: Session = Depends(get_db)):

        self.db = db

    def obtener_tarifas_disponibles(
        self,
        id_zona: int,
        peso_kg: Decimal,
        fecha_cotizacion: date
    ):

        if peso_kg <= 0:

            raise ValueError("El peso debe ser mayor a cero")

        tarifas = self.db.query(Tarifa).join(
            Paqueteria,
            Tarifa.id_paqueteria == Paqueteria.id_paqueteria
        ).filter(
            Tarifa.activo == True,
            Paqueteria.activo == True,
            Tarifa.id_zona == id_zona,
            Tarifa.peso_min < peso_kg,
            Tarifa.peso_max >= peso_kg,
            Tarifa.vigencia_desde <= fecha_cotizacion,
            or_(
                Tarifa.vigencia_hasta >= fecha_cotizacion,
                Tarifa.vigencia_hasta.is_(None)
            )
        ).order_by(
            Tarifa.precio.asc()
        ).all()

        return tarifas