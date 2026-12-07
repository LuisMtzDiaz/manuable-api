from math import radians, sin, cos, sqrt, atan2


RADIO_TIERRA_KM = 6371.0


def calcular_distancia(
    latitud_origen: float,
    longitud_origen: float,
    latitud_destino: float,
    longitud_destino: float
):

    latitud_origen = radians(latitud_origen)
    longitud_origen = radians(longitud_origen)

    latitud_destino = radians(latitud_destino)
    longitud_destino = radians(longitud_destino)

    diferencia_latitud = latitud_destino - latitud_origen
    diferencia_longitud = longitud_destino - longitud_origen

    a = (
        sin(diferencia_latitud / 2) ** 2
        + cos(latitud_origen)
        * cos(latitud_destino)
        * sin(diferencia_longitud / 2) ** 2
    )

    a = max(0.0, min(1.0, a))

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    distancia = RADIO_TIERRA_KM * c

    return distancia

