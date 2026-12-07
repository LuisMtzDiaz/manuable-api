# Manuable API

API REST para la cotización de envíos y la administración de leads
Fullstack de Manuable.

## Tecnologías

- Python 3.12
- FastAPI
- PostgreSQL 15
- SQLAlchemy
- Alembic
- JWT y Argon2
- Pytest
- Docker y Docker Compose

## Requisitos

- Git
- Docker
- Docker Compose

No es necesario instalar Python, Node.js ni PostgreSQL en el equipo local.

## Instalación y ejecución

Clonar los repositorios:

```bash
git clone https://github.com/LuisMtzDiaz/manuable-api.git
git clone https://github.com/LuisMtzDiaz/manuable-app.git
```

Iniciar el backend:

```bash
cd manuable-api
docker compose up --build -d
```

Iniciar el frontend:

```bash
cd ../manuable-app
docker compose up --build -d
```

Durante el inicio del backend se realizan automáticamente:

- Inicialización de PostgreSQL.
- Ejecución de migraciones.
- Carga de catálogos.
- Creación del usuario administrador.
- Importación y validación de tarifas.
- Inicio de la API REST.

## Acceso a la aplicación

| Servicio | URL |
|---|---|
| Frontend | http://localhost:4200 |
| API REST | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |
| Panel administrativo | http://localhost:4200/admin/leads |

## Acceso administrativo

El usuario administrador se crea automáticamente durante
la inicialización del backend.


Credenciales predeterminadas:

| Campo | Valor |
|---|---|
| Correo electrónico | admin@gmail.com |
| Contraseña | admin123 |


Las credenciales se configuran mediante las variables
ADMIN_EMAIL y ADMIN_PASSWORD del archivo docker-compose.yml
o mediante variables de entorno.

Las credenciales predeterminadas son exclusivamente
para el entorno local de demostración.

## Funcionalidades

- Cotización pública de envíos.
- Consulta de coordenadas mediante Zippopotam.
- Cálculo de distancia entre códigos postales.
- Determinación de zonas de envío.
- Consulta de tarifas por peso, zona y vigencia.
- Registro de leads y cotizaciones.
- Historial de cotizaciones por lead.
- Autenticación mediante JWT.
- Renovación y revocación de sesiones.
- Importación y validación de tarifas CSV.

## Arquitectura

El backend se organiza por módulos funcionales,
separando las responsabilidades de cada componente:

- Router: exposición de endpoints HTTP.
- Service: validaciones y lógica de negocio.
- Repository: acceso a la base de datos.
- Models: entidades, filtros y modelos de entrada y salida.


## Endpoints principales

| Método | Endpoint | Acceso |
|---|---|---|
| POST | /api/v1/cotizaciones | Público |
| GET | /api/v1/leads | Administrador |
| GET | /api/v1/leads/{id_lead}/cotizaciones | Administrador |
| POST | /api/v1/auth/login | Público |
| POST | /api/v1/auth/refresh | Token de renovación |
| POST | /api/v1/auth/logout | Token de renovación |

La documentación de los endpoints está disponible
mediante Swagger.

## Importación de tarifas

El proceso de importación valida y normaliza los registros
del archivo data/tarifas.csv.

Resultados de la Fase 1:

| Concepto | Registros |
|---|---:|
| Registros originales | 108 |
| Cargados sin correcciones | 0 |
| Corregidos y aceptados | 47 |
| Rechazados | 61 |

El reporte detallado se encuentra en:

`reportes/reporte_importacion_tarifas.csv`

La importación puede ejecutarse nuevamente sin duplicar
las tarifas previamente registradas.

## Pruebas automatizadas

Con los contenedores iniciados, ejecutar desde manuable-api:

```bash
docker compose exec api python -m scripts.ejecutar_pruebas
```

El script prepara una base de datos independiente,
ejecuta las migraciones y posteriormente las pruebas.

Las consultas a servicios externos se simulan durante
las pruebas automatizadas.

Resultados al cierre de la Fase 1:

- Backend: 176 pruebas aprobadas.
- Frontend: 42 pruebas aprobadas.
- Total: 218 pruebas aprobadas.

## Detener los servicios

Ejecutar desde cada repositorio:

```bash
docker compose down
```

Los datos de PostgreSQL se conservan mediante un volumen
persistente de Docker.

## Documentación adicional

- DECISIONES.md: decisiones técnicas y limitaciones.
- ENTREGA_FASE_1.md: resumen de entrega para Growth.

## Repositorio frontend

https://github.com/LuisMtzDiaz/manuable-app