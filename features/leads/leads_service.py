import logging
from features.leads.models.leads_model import LeadFilter, LeadDto
from features.leads.leads_repository import LeadsRepository
from models.execution_model import Execution
from features.cotizaciones.cotizaciones_repository import CotizacionesRepository
from features.cotizaciones.models.cotizaciones_model import CotizacionHistorialDto

logger = logging.getLogger(__name__)


def get_leads(
    filtro: LeadFilter,
    leads_repository: LeadsRepository
) -> Execution[list[LeadDto]]:

    try:

        if filtro.id_lead is not None and filtro.id_lead <= 0:

            return Execution[list[LeadDto]](
                success=False,
                message="El identificador del lead debe ser mayor a cero"
            )

        leads = leads_repository.get_leads(filtro)

        return Execution[list[LeadDto]](
            success=True,
            message="Leads consultados correctamente",
            data=leads
        )

    except Exception:

        logger.exception(
            "Error al consultar los leads"
        )

        return Execution[list[LeadDto]](
            success=False,
            message="Ocurrió un error al consultar los leads"
        )



def get_cotizaciones_por_lead(
    id_lead: int,
    cotizaciones_repository: CotizacionesRepository
) -> Execution[list[CotizacionHistorialDto]]:

    try:

        if id_lead <= 0:

            return Execution(
                success=False,
                message="El identificador del lead debe ser mayor a cero"
            )

        cotizaciones = cotizaciones_repository.get_cotizaciones_por_lead(
            id_lead
        )

        return Execution(
            success=True,
            message="Cotizaciones consultadas correctamente",
            data=cotizaciones
        )

    except Exception:

        logger.exception(
            "Error al consultar las cotizaciones del lead"
        )

        return Execution(
            success=False,
            message="Ocurrió un error al consultar las cotizaciones"
        )