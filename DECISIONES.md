# Decisiones técnicas

## Fase 1

### 1. Selección de tecnologías

Se seleccionó FastAPI como framework de backend por su
facilidad para desarrollar APIs REST, integración con
Python y generación automática de documentación.

Se utilizó PostgreSQL como base de datos relacional,
SQLAlchemy como ORM y Alembic para administrar los cambios
en la estructura de la base de datos.

Para el frontend se seleccionó Angular con TypeScript
y Angular Material, facilitando la organización por
componentes y la creación de interfaces reutilizables.

### 2. Arquitectura

Se implementó una arquitectura organizada por módulos
funcionales, separando routers, servicios, repositorios
y modelos.

Esta separación permite mantener la lógica de negocio
independiente del acceso a datos y facilita las pruebas
y el mantenimiento.

Se utilizan modelos DAO para representar datos de entrada,
DTO para respuestas y Filter para criterios de consulta.


### 3. Modelo de base de datos

Se diseñó una base de datos relacional que separa
los siguientes conceptos:

- Tipos de servicios.
- Paqueterías.
- Zonas.
- Tarifas.
- Leads.
- Cotizaciones.
- Opciones de cotización.
- Usuarios.
- Roles.
- Tokens de usuarios.

Los registros incluyen campos de auditoría para identificar
su creación, modificación y estado.

Las tarifas cuentan con fechas de vigencia para facilitar
actualizaciones posteriores sin modificar el código
de cotización.

### 4. Cálculo de distancia

Se utiliza la API pública Zippopotam para obtener las
coordenadas de los códigos postales.

Se decidió utilizar distancia geográfica en línea recta,
debido a que no se proporcionó un servicio de cálculo
de rutas terrestres.

Cuando un código postal contiene varias localidades,
se utilizan las primeras coordenadas válidas disponibles.

La distancia obtenida es aproximada y no representa
necesariamente la distancia real recorrida por la
paquetería.

### 5. Determinación de zonas

Se establecieron los siguientes intervalos:

| Zona | Distancia |
|---|---|
| Zona 1 | De 0 a 100 km |
| Zona 2 | Mayor a 100 y hasta 500 km |
| Zona 3 | Mayor a 500 y hasta 1,000 km |
| Zona 4 | Mayor a 1,000 km |

Los límites se almacenan en la base de datos para permitir
su modificación sin realizar cambios en el código.



### 6. Importación y limpieza de tarifas

Se decidió utilizar la biblioteca estándar csv de Python
para evitar dependencias adicionales.

Durante la importación se aplican las siguientes reglas:

- Normalización de nombres de paqueterías.
- Normalización de nombres de zonas.
- Conversión de gramos a kilogramos.
- Normalización de formatos monetarios.
- Normalización de fechas.
- Conservación de rangos de días de entrega.
- Validación de precios positivos.
- Identificación de registros duplicados.
- Identificación de rangos de peso superpuestos.
- Identificación de precios atípicos.

Cuando falta la unidad de peso, únicamente se intenta
inferirla si los valores coinciden con los rangos
reconocidos durante el análisis del archivo.

Esta inferencia constituye un supuesto que debe ser
confirmado por Comercial.

Los registros sin información indispensable, como precio,
fecha de vigencia o días de entrega, se rechazan.

No se generan precios para completar información faltante.

### 7. Detección de precios atípicos

Se utiliza la mediana de los precios de registros con
rangos de peso y fechas de inicio equivalentes como
referencia.

La comparación se realiza cuando existen al menos tres
registros en el grupo.

Se rechazan precios superiores a diez veces la mediana
o inferiores a una décima parte de esta.

Esta regla es heurística y no garantiza que todos los
precios aceptados sean correctos ni que todos los precios
rechazados sean incorrectos.

Se recomienda que Comercial revise los registros
identificados antes de incorporarlos nuevamente.

### 8. Cobertura de paqueterías

Se considera que una paquetería tiene una opción
disponible cuando se encuentra activa y cuenta con una
tarifa vigente para la zona y el peso solicitado.

No se cuenta con información de cobertura real por
código postal de cada paquetería.

Por lo tanto, la disponibilidad mostrada representa
una estimación basada en las tarifas proporcionadas.

### 9. Registro de leads y cotizaciones

Los leads se identifican mediante su correo electrónico,
normalizado a minúsculas y sin espacios adicionales.

Un mismo lead puede realizar múltiples cotizaciones.

Las solicitudes válidas se registran incluso cuando
no existen opciones de envío o no se pueden obtener
las coordenadas del código postal.

Las opciones de cotización conservan el precio y los
días de entrega ofrecidos al momento de realizar
la consulta.

El registro del lead, la cotización y sus opciones
se realiza dentro de una misma transacción.

### 10. Autenticación y seguridad

El panel administrativo utiliza autenticación mediante
JWT y refresh tokens.

Las contraseñas se almacenan mediante hashes Argon2.
Los tokens registrados en la base de datos se almacenan
mediante hashes SHA-256.

Se implementó la renovación y revocación de sesiones.

El frontend utiliza guards e interceptores para
administrar el acceso y la renovación de tokens.

La autorización también se valida en el backend,
independientemente de las restricciones del frontend.

Las credenciales predeterminadas son únicamente
para demostración local y deben sustituirse antes
de un despliegue productivo.

### 11. Docker y repositorios

Se decidió mantener dos repositorios independientes:

- manuable-api
- manuable-app

Cada repositorio cuenta con su propio Dockerfile
y configuración de Docker Compose.

El backend inicializa automáticamente PostgreSQL,
las migraciones, los catálogos, el administrador
y las tarifas.


### 12. Pruebas automatizadas

Se implementaron pruebas unitarias y de integración
para el backend mediante Pytest.

Las pruebas utilizan una base de datos independiente
y simulan las respuestas de servicios externos.

Al cierre de la Fase 1 se aprobaron 218 pruebas:
176 del backend y 42 del frontend.

### 13. Limitaciones y mejoras pendientes

- La disponibilidad de códigos postales depende
  de la cobertura de Zippopotam.
- Las distancias son geográficas y no representan
  rutas reales de transporte.
- Las tarifas rechazadas requieren revisión de Comercial.
- No se dispone de cobertura real por código postal
  de cada paquetería.
- No se ha verificado la ejecución directamente
  en una Mac con Apple Silicon.
