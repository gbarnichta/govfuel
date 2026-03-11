# Guía de despliegue institucional

## Desarrollo local

```bash
docker compose up --build
```

## Staging / Producción

1. Definir variables por ambiente.
2. Provisionar infraestructura con Terraform.
3. Desplegar backend/frontend en servicios administrados.
4. Configurar dominios, TLS, CORS y observabilidad.
5. Ejecutar migraciones y smoke tests.

## Recomendación

Iniciar con piloto de una institución, validar operación 4-8 semanas y luego ampliar por regiones.
