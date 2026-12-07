from datetime import datetime, timezone
from fastapi import Depends
from sqlalchemy.orm import Session
from configuration.database import get_db
from features.leads.models.leads_model import Lead
from sqlalchemy import func
from features.leads.models.leads_model import Lead, LeadFilter, LeadDto
from features.cotizaciones.models.cotizaciones_model import Cotizacion

class LeadsRepository:

    def __init__(self, db: Session = Depends(get_db)):

        self.db = db

    def obtener_por_correo(self, correo: str):

        correo = correo.strip().lower()

        lead = self.db.query(Lead).filter(
            Lead.correo == correo
        ).one_or_none()

        return lead

    def registrar_lead(self, correo: str):

        correo = correo.strip().lower()

        fecha_actual = datetime.now(timezone.utc).replace(
            tzinfo=None
        )

        lead = Lead(
            correo=correo,
            nombre=None,
            activo=True,
            fecha_creacion=fecha_actual,
            creado_por="sys",
            fecha_modificacion=fecha_actual,
            modificado_por="sys"
        )

        self.db.add(lead)
        self.db.flush()

        return lead

    def obtener_o_registrar_lead(self, correo: str):

        lead = self.obtener_por_correo(correo)

        if lead is not None:

            return lead

        return self.registrar_lead(correo)


    def get_leads(self, filtro: LeadFilter) -> list[LeadDto]:

        query = self.db.query(
            Lead.id_lead,
            Lead.activo,
            Lead.correo,
            Lead.nombre,
            Lead.fecha_creacion,
            func.count(Cotizacion.id_cotizacion).label(
                "total_cotizaciones"
            ),
            func.max(Cotizacion.fecha_creacion).label(
                "ultima_cotizacion"
            )
        ).outerjoin(
            Cotizacion,
            Lead.id_lead == Cotizacion.id_lead
        )

        if filtro.id_lead is not None:

            query = query.filter(
                Lead.id_lead == filtro.id_lead
            )

        if filtro.correo is not None and filtro.correo.strip():

            query = query.filter(
                Lead.correo.ilike(f"%{filtro.correo.strip()}%")
            )

        if filtro.activo is not None:

            query = query.filter(
                Lead.activo == filtro.activo
            )

        query = query.group_by(
            Lead.id_lead,
            Lead.correo,
            Lead.nombre,
            Lead.activo,
            Lead.fecha_creacion
        )

        registros = query.order_by(
            Lead.fecha_creacion.desc()
        ).all()

        leads = []

        for registro in registros:

            lead = LeadDto(
                id_lead=registro.id_lead,
                correo=registro.correo,
                nombre=registro.nombre,
                activo=registro.activo,
                fecha_creacion=registro.fecha_creacion,
                total_cotizaciones=registro.total_cotizaciones,
                ultima_cotizacion=registro.ultima_cotizacion
            )

            leads.append(lead)

        return leads