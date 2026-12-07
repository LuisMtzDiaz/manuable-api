import re
import httpx


URL_BASE = "https://api.zippopotam.us/mx"


def consultar_codigo_postal(codigo_postal: str):

    codigo_postal = codigo_postal.strip()

    if not re.fullmatch(r"[0-9]{5}", codigo_postal):

        raise ValueError(
            "El código postal debe contener 5 dígitos"
        )

    try:

        respuesta = httpx.get(
            f"{URL_BASE}/{codigo_postal}",
            timeout=10.0
        )

    except httpx.RequestError as error:

        raise RuntimeError(
            "No fue posible consultar el servicio de códigos postales"
        ) from error

    if respuesta.status_code == 404:

        return None

    if respuesta.status_code != 200:

        raise RuntimeError(
            "Error en el servicio de códigos postales"
        )

    return respuesta.json()


def obtener_coordenadas(codigo_postal: str):

    resultado = consultar_codigo_postal(codigo_postal)

    if resultado is None:

        return None

    lugares = resultado.get("places", [])

    for lugar in lugares:

        try:

            latitud = float(lugar["latitude"])
            longitud = float(lugar["longitude"])

        except (KeyError, ValueError, TypeError):

            continue

        if -90 <= latitud <= 90 and -180 <= longitud <= 180:

            return {
                "latitud": latitud,
                "longitud": longitud
            }

    return None