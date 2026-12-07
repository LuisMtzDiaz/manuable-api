import csv
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from statistics import median
from datetime import datetime, timezone, timedelta
from configuration.database import SessionLocal
from features.paqueterias.models.paqueterias_model import Paqueteria
from features.zonas.models.zonas_model import Zona
from features.tarifas.models.tarifas_model import Tarifa

RUTA_ARCHIVO = Path(__file__).resolve().parent.parent / "data" / "tarifas.csv"
RUTA_REPORTE = (Path(__file__).resolve().parent.parent / "reportes" / "reporte_importacion_tarifas.csv"
)

def leer_tarifas():

    tarifas = []

    with open(RUTA_ARCHIVO, mode="r", encoding="utf-8-sig", newline="") as archivo:

        lector = csv.DictReader(archivo)

        for numero_fila, fila in enumerate(lector, start=2):

            tarifas.append({
                "numero_fila": numero_fila,
                "datos": fila
            })

    return tarifas

def normalizar_paqueteria(valor):

    valor = " ".join(valor.strip().lower().split())

    equivalencias = {
        "dhl": "DHL",
        "dhl express": "DHL",
        "d.h.l.": "DHL",
        "estafeta": "Estafeta",
        "estafeta mexicana": "Estafeta",
        "fedex": "FedEx",
        "fed ex": "FedEx",
        "federal express": "FedEx",
        "redpack": "Redpack",
        "red pack": "Redpack"
    }

    if valor not in equivalencias:
        raise ValueError(f"Paquetería desconocida: {valor}")

    return equivalencias[valor]


def normalizar_zona(valor):

    valor = valor.strip().lower()

    coincidencia = re.fullmatch(r"(?:zona\s*|z\s*)?([1-4])", valor)

    if coincidencia is None:
        raise ValueError(f"Zona inválida: {valor}")

    return int(coincidencia.group(1))


def normalizar_precio(valor):

    valor = valor.strip().upper()

    if not valor:
        raise ValueError("Precio faltante")

    valor = valor.removeprefix("$").strip()
    valor = valor.removesuffix("MXN").strip()

    if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d{1,2})?", valor):
        valor = valor.replace(",", "")

    elif re.fullmatch(r"\d+,\d{1,2}", valor):
        valor = valor.replace(",", ".")

    if not re.fullmatch(r"-?\d+(\.\d{1,2})?", valor):
        raise ValueError(f"Formato de precio inválido: {valor}")

    try:
        precio = Decimal(valor)

    except InvalidOperation:
        raise ValueError(f"Precio inválido: {valor}")

    if precio <= 0:
        raise ValueError("El precio debe ser mayor a cero")

    if precio > Decimal("99999999.99"):
        raise ValueError("El precio excede la capacidad de la columna")

    return precio.quantize(Decimal("0.01"))


def normalizar_dias_entrega(valor):

    valor = valor.strip().lower()

    if not valor:
        raise ValueError("Días de entrega faltantes")

    coincidencia = re.fullmatch(
        r"(\d+)(?:\s*-\s*(\d+))?(?:\s*d[ií]as?)?",
        valor
    )

    if coincidencia is None:
        raise ValueError(f"Días de entrega inválidos: {valor}")

    dias_min = int(coincidencia.group(1))
    dias_max = int(coincidencia.group(2) or dias_min)

    if dias_min <= 0 or dias_max < dias_min:
        raise ValueError("Rango de días de entrega inválido")

    return dias_min, dias_max


def normalizar_fecha(valor):

    valor = valor.strip().lower()

    if not valor:
        raise ValueError("Fecha de vigencia faltante")

    meses = {
        "ene": "01",
        "feb": "02",
        "mar": "03",
        "abr": "04",
        "may": "05",
        "jun": "06",
        "jul": "07",
        "ago": "08",
        "sep": "09",
        "oct": "10",
        "nov": "11",
        "dic": "12"
    }

    for mes, numero in meses.items():
        valor = valor.replace(f"-{mes}-", f"-{numero}-")

    formatos = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y"
    ]

    for formato in formatos:

        try:
            return datetime.strptime(valor, formato).date()

        except ValueError:
            continue

    raise ValueError(f"Fecha inválida: {valor}")

def normalizar_peso(peso_min, peso_max, unidad):

    unidad = unidad.strip().lower()

    try:

        peso_min = Decimal(peso_min.strip())
        peso_max = Decimal(peso_max.strip())

    except InvalidOperation:
        raise ValueError("Peso inválido o faltante")

    if not peso_min.is_finite() or not peso_max.is_finite():
        raise ValueError("Peso inválido")

    if peso_min < 0:
        raise ValueError("El peso mínimo no puede ser negativo")

    if peso_max <= peso_min:
        raise ValueError("Rango de peso inválido")

    # Recuperar unidades faltantes
    if not unidad:

        rangos_kg = {
            (0, 1),
            (1, 3),
            (3, 5),
            (5, 10),
            (10, 20),
            (20, 30)
        }

        rango = (peso_min, peso_max)

        if rango in rangos_kg:

            unidad = "kg"

        elif (peso_min / 1000, peso_max / 1000) in rangos_kg:

            unidad = "g"

        else:

            raise ValueError("No fue posible determinar la unidad de peso")

    # Convertir gramos a kilogramos
    if unidad == "g":

        peso_min /= Decimal("1000")
        peso_max /= Decimal("1000")

    elif unidad != "kg":

        raise ValueError(f"Unidad de peso inválida: {unidad}")

    if peso_max > Decimal("9999999.999"):
        raise ValueError("El peso excede la capacidad de la columna")

    precision = Decimal("0.001")

    if peso_min != peso_min.quantize(precision) or peso_max != peso_max.quantize(precision):
        raise ValueError("El peso excede la precisión permitida")

    return peso_min.quantize(precision), peso_max.quantize(precision)



def validar_duplicados(tarifas):

    grupos = {}

    validas = []
    rechazadas = []

    for tarifa in tarifas:

        datos = tarifa["datos_normalizados"]

        clave = (
            datos["paqueteria"],
            datos["zona"],
            datos["peso_min"],
            datos["peso_max"],
            datos["vigencia_desde"]
        )

        if clave not in grupos:
            grupos[clave] = []

        grupos[clave].append(tarifa)

    for grupo in grupos.values():

        referencia = grupo[0]["datos_normalizados"]

        conflicto = any(
            tarifa["datos_normalizados"] != referencia
            for tarifa in grupo
        )

        if conflicto:

            for tarifa in grupo:

                rechazadas.append({
                    "numero_fila": tarifa["numero_fila"],
                    "datos_originales": tarifa["datos_originales"],
                    "motivo": "Tarifas contradictorias para las mismas condiciones"
                })

            continue

        validas.append(grupo[0])

        for tarifa in grupo[1:]:

            rechazadas.append({
                "numero_fila": tarifa["numero_fila"],
                "datos_originales": tarifa["datos_originales"],
                "motivo": f"Tarifa duplicada de la fila {grupo[0]['numero_fila']}"
            })

    return validas, rechazadas


def normalizar_tarifa(fila):

    paqueteria = normalizar_paqueteria(fila["paqueteria"])

    zona = normalizar_zona(fila["zona"])

    peso_min, peso_max = normalizar_peso(
        fila["peso_min"],
        fila["peso_max"],
        fila["unidad"]
    )

    precio = normalizar_precio(fila["precio"])

    dias_entrega_min, dias_entrega_max = normalizar_dias_entrega(
        fila["dias_entrega"]
    )

    vigencia_desde = normalizar_fecha(fila["vigencia_desde"])

    return {
        "paqueteria": paqueteria,
        "zona": zona,
        "peso_min": peso_min,
        "peso_max": peso_max,
        "precio": precio,
        "dias_entrega_min": dias_entrega_min,
        "dias_entrega_max": dias_entrega_max,
        "vigencia_desde": vigencia_desde
    }


def validar_rangos_superpuestos(tarifas):

    grupos = {}

    validas = []
    rechazadas = []

    for tarifa in tarifas:

        datos = tarifa["datos_normalizados"]

        clave = (
            datos["paqueteria"],
            datos["zona"],
            datos["vigencia_desde"]
        )

        if clave not in grupos:
            grupos[clave] = []

        grupos[clave].append(tarifa)

    for grupo in grupos.values():

        conflictos = {}

        for indice, tarifa in enumerate(grupo):

            datos = tarifa["datos_normalizados"]

            for otra_tarifa in grupo[indice + 1:]:

                otros_datos = otra_tarifa["datos_normalizados"]

                if (
                    datos["peso_min"] < otros_datos["peso_max"]
                    and otros_datos["peso_min"] < datos["peso_max"]
                ):

                    fila = tarifa["numero_fila"]
                    otra_fila = otra_tarifa["numero_fila"]

                    conflictos.setdefault(fila, []).append(otra_fila)
                    conflictos.setdefault(otra_fila, []).append(fila)

        for tarifa in grupo:

            numero_fila = tarifa["numero_fila"]

            if numero_fila in conflictos:

                rechazadas.append({
                    "numero_fila": numero_fila,
                    "datos_originales": tarifa["datos_originales"],
                    "motivo": (
                        "Rango de peso superpuesto con las filas "
                        f"{conflictos[numero_fila]}"
                    )
                })

            else:

                validas.append(tarifa)

    return validas, rechazadas




def validar_precios_atipicos(tarifas):

    grupos = {}

    validas = []
    rechazadas = []

    for tarifa in tarifas:

        datos = tarifa["datos_normalizados"]

        clave = (
            datos["peso_min"],
            datos["peso_max"],
            datos["vigencia_desde"]
        )

        if clave not in grupos:
            grupos[clave] = []

        grupos[clave].append(tarifa)

    for grupo in grupos.values():

        if len(grupo) < 3:

            validas.extend(grupo)

            continue

        precios = [
            tarifa["datos_normalizados"]["precio"]
            for tarifa in grupo
        ]

        precio_referencia = median(precios)

        precio_minimo = precio_referencia / Decimal("10")
        precio_maximo = precio_referencia * Decimal("10")

        for tarifa in grupo:

            datos = tarifa["datos_normalizados"]

            precio = datos["precio"]

            if precio < precio_minimo or precio > precio_maximo:

                rechazadas.append({
                    "numero_fila": tarifa["numero_fila"],
                    "datos_originales": tarifa["datos_originales"],
                    "motivo": (
                        f"Precio atípico: ${precio:,.2f}. "
                        f"Precio de referencia: ${precio_referencia:,.2f}"
                    )
                })

            else:

                validas.append(tarifa)

    return validas, rechazadas


def generar_reporte(validas, rechazadas, normalizadas):

    RUTA_REPORTE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    campos_originales = [
        "paqueteria",
        "zona",
        "peso_min",
        "peso_max",
        "unidad",
        "precio",
        "dias_entrega",
        "vigencia_desde"
    ]

    campos_normalizados = [
        "paqueteria",
        "zona",
        "peso_min",
        "peso_max",
        "precio",
        "dias_entrega_min",
        "dias_entrega_max",
        "vigencia_desde"
    ]

    columnas = (
        ["numero_fila", "estado", "motivo", "correcciones"]
        + [f"{campo}_original" for campo in campos_originales]
        + [f"{campo}_normalizado" for campo in campos_normalizados]
        + ["unidad_normalizada"]
    )

    datos_normalizados = {
        tarifa["numero_fila"]: tarifa["datos_normalizados"]
        for tarifa in normalizadas
    }

    registros = []

    cargadas = 0
    corregidas = 0

    for tarifa in validas:

        correcciones = obtener_correcciones(
            tarifa["datos_originales"],
            tarifa["datos_normalizados"]
        )

        if correcciones:

            estado = "CORREGIDO"
            corregidas += 1

        else:

            estado = "CARGADO"
            cargadas += 1

        registros.append({
            **tarifa,
            "estado": estado,
            "motivo": "",
            "correcciones": "; ".join(correcciones)
        })

    for tarifa in rechazadas:

        normalizado = datos_normalizados.get(
            tarifa["numero_fila"],
            {}
        )

        correcciones = []

        if normalizado:

            correcciones = obtener_correcciones(
                tarifa["datos_originales"],
                normalizado
            )

        registros.append({
            **tarifa,
            "estado": "RECHAZADO",
            "correcciones": "; ".join(correcciones)
        })

    registros.sort(
        key=lambda tarifa: tarifa["numero_fila"]
    )

    with open(
        RUTA_REPORTE,
        mode="w",
        encoding="utf-8-sig",
        newline=""
    ) as archivo:

        escritor = csv.DictWriter(
            archivo,
            fieldnames=columnas
        )

        escritor.writeheader()

        for tarifa in registros:

            original = tarifa["datos_originales"]

            normalizado = datos_normalizados.get(
                tarifa["numero_fila"],
                {}
            )

            fila = {
                "numero_fila": tarifa["numero_fila"],
                "estado": tarifa["estado"],
                "motivo": tarifa["motivo"],
                "correcciones": tarifa["correcciones"]
            }

            for campo in campos_originales:

                fila[f"{campo}_original"] = original.get(
                    campo,
                    ""
                )

            for campo in campos_normalizados:

                fila[f"{campo}_normalizado"] = normalizado.get(
                    campo,
                    ""
                )

            fila["unidad_normalizada"] = (
                "kg" if normalizado else ""
            )

            escritor.writerow(fila)

    return cargadas, corregidas


def importar_tarifas():

    tarifas = leer_tarifas()

    normalizadas = []
    rechazadas = []

    for tarifa in tarifas:

        numero_fila = tarifa["numero_fila"]
        datos = tarifa["datos"]

        try:

            datos_normalizados = normalizar_tarifa(datos)

            normalizadas.append({
                "numero_fila": numero_fila,
                "datos_originales": datos,
                "datos_normalizados": datos_normalizados
            })

        except ValueError as error:

            rechazadas.append({
                "numero_fila": numero_fila,
                "datos_originales": datos,
                "motivo": str(error)
            })

    # Validar duplicados
    validas, rechazadas_duplicados = validar_duplicados(normalizadas)

    rechazadas.extend(rechazadas_duplicados)

    # Validar rangos superpuestos
    validas, rechazadas_rangos = validar_rangos_superpuestos(validas)

    rechazadas.extend(rechazadas_rangos)

    # Validar precios atípicos
    validas, rechazadas_precios = validar_precios_atipicos(validas)

    rechazadas.extend(rechazadas_precios)

    print("\n--- Validación de duplicados ---")

    for tarifa in rechazadas_duplicados:

        print(
            f"Fila {tarifa['numero_fila']}: "
            f"{tarifa['motivo']}"
        )

    print("\n--- Validación de rangos superpuestos ---")

    for tarifa in rechazadas_rangos:

        print(
            f"Fila {tarifa['numero_fila']}: "
            f"{tarifa['motivo']}"
        )

    print("\n--- Validación de precios atípicos ---")

    for tarifa in rechazadas_precios:

        print(
            f"Fila {tarifa['numero_fila']}: "
            f"{tarifa['motivo']}"
        )   

    print("\n--- Resultado del procesamiento ---")
    print(f"Total de registros: {len(tarifas)}")
    print(f"Registros normalizados: {len(normalizadas)}")
    print(f"Rechazados por duplicidad o conflicto: {len(rechazadas_duplicados)}")
    print(f"Rechazados por rangos superpuestos: {len(rechazadas_rangos)}")
    print(f"Registros válidos hasta el momento: {len(validas)}")
    print(f"Rechazados por precios atípicos: {len(rechazadas_precios)}")
    print(f"Total de registros rechazados: {len(rechazadas)}")

    # Guardar tarifas en PostgreSQL
    insertadas, existentes = guardar_tarifas(validas)

    print("\n--- Importación a PostgreSQL ---")
    print(f"Tarifas insertadas: {insertadas}")
    print(f"Tarifas existentes: {existentes}")

    # Generar reporte de importación
    cargadas, corregidas = generar_reporte(
        validas,
        rechazadas,
        normalizadas
    )

    print("\n--- Reporte de importación ---")
    print(f"Total de registros: {len(tarifas)}")
    print(f"Registros cargados sin correcciones: {cargadas}")
    print(f"Registros corregidos: {corregidas}")
    print(f"Registros rechazados: {len(rechazadas)}")
    print(f"Total de registros válidos: {cargadas + corregidas}")
    print(f"Reporte generado: {RUTA_REPORTE}")


def actualizar_vigencias(db):

    tarifas = db.query(Tarifa).order_by(
        Tarifa.id_paqueteria,
        Tarifa.id_zona,
        Tarifa.peso_min,
        Tarifa.peso_max,
        Tarifa.vigencia_desde
    ).all()

    grupos = {}

    for tarifa in tarifas:

        clave = (
            tarifa.id_paqueteria,
            tarifa.id_zona,
            tarifa.peso_min,
            tarifa.peso_max
        )

        if clave not in grupos:
            grupos[clave] = []

        grupos[clave].append(tarifa)

    for grupo in grupos.values():

        for indice in range(len(grupo) - 1):

            tarifa_actual = grupo[indice]
            tarifa_siguiente = grupo[indice + 1]

            vigencia_hasta = (
                tarifa_siguiente.vigencia_desde - timedelta(days=1)
            )

            if (
                tarifa_actual.vigencia_hasta is None
                or tarifa_actual.vigencia_hasta > vigencia_hasta
            ):

                tarifa_actual.vigencia_hasta = vigencia_hasta

                tarifa_actual.fecha_modificacion = (
                    datetime.now(timezone.utc).replace(tzinfo=None)
                )

                tarifa_actual.modificado_por = "sys"



def guardar_tarifas(tarifas):

    db = SessionLocal()

    insertadas = 0
    existentes = 0

    try:

        fecha_actual = datetime.now(timezone.utc).replace(tzinfo=None)

        tarifas_ordenadas = sorted(
            tarifas,
            key=lambda tarifa: tarifa["datos_normalizados"]["vigencia_desde"]
        )

        for tarifa in tarifas_ordenadas:

            datos = tarifa["datos_normalizados"]

            paqueteria = db.query(Paqueteria).filter(
                Paqueteria.nombre == datos["paqueteria"]
            ).first()

            if paqueteria is None:

                raise ValueError(
                    f"Paquetería no encontrada: {datos['paqueteria']}"
                )

            zona = db.query(Zona).filter(
                Zona.nombre == f"Zona {datos['zona']}"
            ).first()

            if zona is None:

                raise ValueError(
                    f"Zona no encontrada: {datos['zona']}"
                )

            tarifa_existente = db.query(Tarifa).filter(
                Tarifa.id_paqueteria == paqueteria.id_paqueteria,
                Tarifa.id_zona == zona.id_zona,
                Tarifa.peso_min == datos["peso_min"],
                Tarifa.peso_max == datos["peso_max"],
                Tarifa.vigencia_desde == datos["vigencia_desde"]
            ).first()

            if tarifa_existente is not None:

                if (
                    tarifa_existente.precio != datos["precio"]
                    or tarifa_existente.dias_entrega_min != datos["dias_entrega_min"]
                    or tarifa_existente.dias_entrega_max != datos["dias_entrega_max"]
                ):

                    raise ValueError(
                        f"Conflicto con una tarifa existente. "
                        f"Fila: {tarifa['numero_fila']}"
                    )

                existentes += 1

                continue

            nueva_tarifa = Tarifa(
                id_paqueteria=paqueteria.id_paqueteria,
                id_zona=zona.id_zona,
                peso_min=datos["peso_min"],
                peso_max=datos["peso_max"],
                precio=datos["precio"],
                dias_entrega_min=datos["dias_entrega_min"],
                dias_entrega_max=datos["dias_entrega_max"],
                vigencia_desde=datos["vigencia_desde"],
                vigencia_hasta=None,
                activo=True,
                fecha_creacion=fecha_actual,
                creado_por="sys",
                fecha_modificacion=fecha_actual,
                modificado_por="sys"
            )

            db.add(nueva_tarifa)

            db.flush()

            insertadas += 1

        actualizar_vigencias(db)

        db.commit()

        return insertadas, existentes

    except Exception:

        db.rollback()

        raise

    finally:

        db.close()



def obtener_correcciones(original, normalizado):

    correcciones = []

    if original["paqueteria"] != normalizado["paqueteria"]:

        correcciones.append("Nombre de paquetería normalizado")

    if original["zona"] != str(normalizado["zona"]):

        correcciones.append("Formato de zona normalizado")

    unidad = original["unidad"].strip().lower()

    if not unidad:

        correcciones.append("Unidad de peso inferida según el rango")

    elif unidad == "g":

        correcciones.append("Conversión de gramos a kilogramos")

    elif original["unidad"] != "kg":

        correcciones.append("Formato de unidad normalizado")

    if unidad == "kg":

        if (
            original["peso_min"] != original["peso_min"].strip()
            or original["peso_max"] != original["peso_max"].strip()
        ):

            correcciones.append("Formato de peso normalizado")

    if original["precio"] != str(normalizado["precio"]):

        correcciones.append("Formato de precio normalizado")

    dias_min = normalizado["dias_entrega_min"]
    dias_max = normalizado["dias_entrega_max"]

    dias_entrega = (
        str(dias_min)
        if dias_min == dias_max
        else f"{dias_min}-{dias_max}"
    )

    if original["dias_entrega"] != dias_entrega:

        correcciones.append("Formato de días de entrega normalizado")

    if original["vigencia_desde"] != str(normalizado["vigencia_desde"]):

        correcciones.append("Formato de fecha normalizado")

    return correcciones



if __name__ == "__main__":
    importar_tarifas()