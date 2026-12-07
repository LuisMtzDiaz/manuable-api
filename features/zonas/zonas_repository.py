from fastapi import Depends
from sqlalchemy import or_
from sqlalchemy.orm import Session
from configuration.database import get_db
from features.zonas.models.zonas_model import Zona


class ZonasRepository:

    def __init__(self, db: Session = Depends(get_db)):

        self.db = db

    def obtener_zona_por_distancia(self, distancia_km: float):

        if distancia_km < 0:

            raise ValueError("La distancia no puede ser negativa")

        zona = self.db.query(Zona).filter(
            Zona.activo == True,
            or_(
                Zona.distancia_min_km < distancia_km,
                Zona.distancia_min_km == 0
            ),
            or_(
                Zona.distancia_max_km >= distancia_km,
                Zona.distancia_max_km.is_(None)
            )
        ).one_or_none()

        return zona