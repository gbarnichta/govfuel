# Capacidad y Escalamiento

Para operación nacional se recomienda:

- API en múltiples instancias con autoscaling
- PostgreSQL administrado con replicas
- Kafka administrado con particiones por dominio
- Redis administrado con alta disponibilidad
- almacenamiento externo para archivos y exportaciones
- observabilidad centralizada y alertas por SLO

Ver detalle técnico en `docs/scaling-strategy.md`.
