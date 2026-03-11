# Arquitectura Cloud de GovFuel (Fase 7)

GovFuel queda preparado para despliegue en AWS, GCP o Azure con una arquitectura equivalente:

- Frontend React servido por CDN + storage estático.
- API FastAPI detrás de balanceador (L7).
- PostgreSQL administrado con réplicas de lectura.
- Redis administrado para cache, colas y límites.
- Kafka administrado para eventos y extracción.
- Storage de archivos para recibos y paquetes de exportación.
- Observabilidad central con logs, métricas y alertas.

## Diagrama conceptual

```mermaid
flowchart LR
    U["Usuarios institucionales"] --> CDN["CDN / Frontend React"]
    CDN --> LB["Load Balancer"]
    LB --> API["FastAPI API"]
    API --> PG["PostgreSQL administrado"]
    API --> REDIS["Redis administrado"]
    API --> KAFKA["Kafka administrado"]
    API --> OBJ["Storage de archivos"]
    KAFKA --> ETL["Extracción / Read Models"]
    ETL --> RPT["Tableros y reportes"]
```

## Mapeo por proveedor

- AWS: CloudFront, ALB, ECS/EKS, RDS PostgreSQL, ElastiCache Redis, MSK, S3.
- GCP: Cloud CDN, Cloud Load Balancing, GKE/Cloud Run, Cloud SQL, Memorystore, Pub/Sub/Kafka gestionado, GCS.
- Azure: Front Door/CDN, App Gateway, AKS/App Service, Azure Database for PostgreSQL, Azure Cache for Redis, Event Hubs/Kafka, Blob Storage.

## Notas de despliegue

- Mantener `docker-compose` para desarrollo local.
- Usar variables por ambiente (`development`, `staging`, `production`).
- Mantener compatibilidad de APIs y contratos de eventos para migraciones graduales.
