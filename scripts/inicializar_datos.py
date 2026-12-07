from scripts.cargar_catalogos import cargar_catalogos
from scripts.importar_tarifas import importar_tarifas
from scripts.cargar_usuarios import cargar_usuarios

def inicializar_datos():

    print("\n--- Inicialización de datos ---")

    print("\nCargando catálogos...")

    cargar_catalogos()

    print("\nCargando usuarios...")
    cargar_usuarios()

    print("\nCatálogos cargados correctamente")

    print("\nImportando tarifas...")

    importar_tarifas()

    print("\n--- Inicialización completada correctamente ---")


if __name__ == "__main__":
    inicializar_datos()