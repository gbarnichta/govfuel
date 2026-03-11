# Estrategia de Escalamiento de GovFuel

## Objetivo
Escalar GovFuel desde piloto institucional a operación nacional dominicana.

## Estrategias

1. API autoescalable
- Escalar horizontalmente FastAPI por CPU, latencia p95 y cola de requests.

2. Base de datos
- Separar lectura/escritura.
- Crear réplicas de lectura para dashboards y reportes.
- Particionar tablas de alto volumen por mes.

3. Kafka y extracción
- Incrementar particiones de tópicos de autorización/transacción.
- Consumidores por grupos para ETL y fraude asíncrono.
- Reprocesamiento controlado con idempotencia.

4. Redis distribuido
- Usar Redis administrado con réplica y failover.
- Mantener TTL en claves de rate limiting y sesión.

5. Separación de servicios
- Mantener API transaccional (OLTP) separada de reporting/read models.
- Exportaciones y analítica pesada en workers dedicados.

## Señales de capacidad

- Latencia autorización p95.
- Transacciones por minuto.
- Consumo de conexión PostgreSQL.
- Lag de consumidores Kafka.
- Saturación de Redis.

## Recomendaciones

- Definir SLO por servicio crítico.
- Pruebas de carga trimestrales.
- Plan de recuperación ante desastre con RPO/RTO formal.
