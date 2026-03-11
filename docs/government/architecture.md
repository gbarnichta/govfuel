# Arquitectura para Instituciones Públicas

GovFuel adopta arquitectura modular:

- API transaccional FastAPI
- base relacional PostgreSQL
- cache y colas rápidas con Redis
- backbone de eventos con Kafka
- read models para reportería masiva
- frontend React en español con enfoque institucional

La arquitectura mantiene operación local con Docker y se proyecta a cloud administrado.
