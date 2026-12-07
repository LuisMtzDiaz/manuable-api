import logging
import re
from email_validator import validate_email, EmailNotValidError
from datetime import datetime, timezone
from decimal import Decimal
from features.cotizaciones.models.cotizaciones_model import (CotizacionDao,CotizacionDto)
from features.cotizaciones.models.opciones_cotizacion_model import (OpcionCotizacionDto)
from features.cotizaciones.cotizaciones_repository import CotizacionesRepository
from features.leads.leads_repository import LeadsRepository
from features.zonas.zonas_repository import ZonasRepository
from features.tarifas.tarifas_repository import TarifasRepository
from integrations.zippopotam import obtener_coordenadas
from utils.geografia import calcular_distancia
from models.execution_model import Execution
from features.cotizaciones.cotizaciones_repository import CotizacionesRepository
from features.cotizaciones.models.cotizaciones_model import CotizacionHistorialDto

logger = logging.getLogger(__name__)


def post_cotizacion(
    solicitud: CotizacionDao,
    cotizaciones_repository: CotizacionesRepository,
    leads_repository: LeadsRepository,
    zonas_repository: ZonasRepository,
    tarifas_repository: TarifasRepository
) -> Execution[CotizacionDto]:

    db = cotizaciones_repository.db

    try:

        # Normalizar datos

        solicitud.codigo_origen = solicitud.codigo_origen.strip()

        solicitud.codigo_destino = solicitud.codigo_destino.strip()

        solicitud.correo = solicitud.correo.strip().lower()

        # Validar código postal de origen

        if not solicitud.codigo_origen:

            return Execution[CotizacionDto](
                success=False,
                message="El código postal de origen es obligatorio"
            )

        if not re.fullmatch(r"[0-9]{5}", solicitud.codigo_origen):

            return Execution[CotizacionDto](
                success=False,
                message="El código postal de origen debe contener 5 dígitos"
            )

        # Validar código postal de destino

        if not solicitud.codigo_destino:

            return Execution[CotizacionDto](
                success=False,
                message="El código postal de destino es obligatorio"
            )

        if not re.fullmatch(r"[0-9]{5}", solicitud.codigo_destino):

            return Execution[CotizacionDto](
                success=False,
                message="El código postal de destino debe contener 5 dígitos"
            )

        # Validar peso

        if solicitud.peso_kg is None:

            return Execution[CotizacionDto](
                success=False,
                message="El peso es obligatorio"
            )

        if not solicitud.peso_kg.is_finite() or solicitud.peso_kg <= 0:

            return Execution[CotizacionDto](
                success=False,
                message="El peso debe ser un número finito mayor a cero"
            )

        if solicitud.peso_kg > Decimal("9999999.999"):

            return Execution[CotizacionDto](
                success=False,
                message="El peso supera el valor máximo permitido"
            )

        if solicitud.peso_kg != solicitud.peso_kg.quantize(Decimal("0.001")):

            return Execution[CotizacionDto](
                success=False,
                message="El peso no puede contener más de 3 decimales"
            )

        # Validar correo

        if not solicitud.correo:

            return Execution[CotizacionDto](
                success=False,
                message="El correo electrónico es obligatorio"
            )

        if len(solicitud.correo) > 255:

            return Execution[CotizacionDto](
                success=False,
                message="El correo no puede superar los 255 caracteres"
            )

        try:

            validate_email(
                solicitud.correo,
                check_deliverability=False
            )

        except EmailNotValidError:

            return Execution[CotizacionDto](
                success=False,
                message="El correo electrónico no es válido"
            )


        zona = None
        distancia_km = None
        tarifas = []

        mensaje = "Cotización realizada correctamente"

        # 1. Obtener coordenadas

        try:

            coordenadas_origen = obtener_coordenadas(
                solicitud.codigo_origen
            )

            coordenadas_destino = obtener_coordenadas(
                solicitud.codigo_destino
            )

        except RuntimeError:

            logger.exception(
                "Error al consultar los códigos postales"
            )

            coordenadas_origen = None
            coordenadas_destino = None

            mensaje = (
                "El servicio de códigos postales "
                "no está disponible temporalmente"
            )

        else:

            if coordenadas_origen is None or coordenadas_destino is None:

                mensaje = (
                    "No fue posible obtener las coordenadas "
                    "de uno o ambos códigos postales"
                )

        # 2. Calcular distancia, zona y tarifas

        if coordenadas_origen is not None and coordenadas_destino is not None:

            distancia = calcular_distancia(
                coordenadas_origen["latitud"],
                coordenadas_origen["longitud"],
                coordenadas_destino["latitud"],
                coordenadas_destino["longitud"]
            )

            zona = zonas_repository.obtener_zona_por_distancia(
                distancia
            )

            distancia_km = Decimal(str(distancia)).quantize(
                Decimal("0.001")
            )

            if zona is None:

                mensaje = "No fue posible determinar la zona del envío"

            else:

                tarifas = tarifas_repository.obtener_tarifas_disponibles(
                    id_zona=zona.id_zona,
                    peso_kg=solicitud.peso_kg,
                    fecha_cotizacion=datetime.now(timezone.utc).date()
                )

                if not tarifas:

                    mensaje = (
                        "No hay opciones de envío disponibles "
                        "para esta cotización"
                    )

        # 3. Validar que no existan múltiples tarifas
        # disponibles para una misma paquetería

        ids_paqueterias = [
            tarifa.id_paqueteria
            for tarifa in tarifas
        ]

        if len(ids_paqueterias) != len(set(ids_paqueterias)):

            raise ValueError(
                "Existen múltiples tarifas aplicables "
                "para una misma paquetería"
            )

        # 4. Obtener o registrar el lead

        lead = leads_repository.obtener_o_registrar_lead(
            solicitud.correo
        )

        # 5. Registrar la cotización

        cotizacion = cotizaciones_repository.registrar_cotizacion(
            id_lead=lead.id_lead,
            id_zona=zona.id_zona if zona is not None else None,
            codigo_origen=solicitud.codigo_origen,
            codigo_destino=solicitud.codigo_destino,
            distancia_km=distancia_km,
            peso_kg=solicitud.peso_kg
        )

        # 6. Registrar las opciones de envío

        opciones = cotizaciones_repository.registrar_opciones_cotizacion(
            id_cotizacion=cotizacion.id_cotizacion,
            tarifas=tarifas
        )

        # 7. Construir los DTO de las opciones

        opciones_dto = []

        for opcion in opciones:

            opcion_dto = OpcionCotizacionDto(
                id_paqueteria=opcion.id_paqueteria,
                paqueteria=opcion.paqueteria.nombre,
                precio_cotizado=opcion.precio_cotizado,
                dias_entrega_min=opcion.dias_entrega_min,
                dias_entrega_max=opcion.dias_entrega_max
            )

            opciones_dto.append(opcion_dto)

        # 8. Construir el DTO de respuesta

        respuesta = CotizacionDto(
            id_cotizacion=cotizacion.id_cotizacion,
            codigo_origen=cotizacion.codigo_origen,
            codigo_destino=cotizacion.codigo_destino,
            peso_kg=cotizacion.peso_kg,
            distancia_km=cotizacion.distancia_km,
            id_zona=cotizacion.id_zona,
            zona=zona.nombre if zona is not None else None,
            opciones=opciones_dto
        )

        # 9. Construir el Execution

        resultado = Execution[CotizacionDto](
            success=True,
            message=mensaje,
            data=respuesta
        )

        # 10. Confirmar la transacción

        db.commit()

        return resultado

    except Exception:

        db.rollback()

        logger.exception(
            "Error al realizar la cotización"
        )

        return Execution[CotizacionDto](
            success=False,
            message="Ocurrió un error al realizar la cotización"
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

        cotizaciones = (
            cotizaciones_repository.get_cotizaciones_por_lead(
                id_lead
            )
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