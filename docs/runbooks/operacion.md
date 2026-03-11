# Runbook de Operación

## Verificación rápida

1. Confirmar servicios:
```bash
docker compose ps
```
2. Verificar health:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/health/ready
```
3. Verificar monitoreo:
```bash
curl -H "Authorization: Bearer <token_admin>" http://localhost:8000/monitoring/overview
```

## Incidentes frecuentes

- API lenta: revisar `docker compose logs backend` y uso de DB.
- Errores de autenticación: validar `SECRET_KEY` y expiración JWT.
- Redis/Kafka caídos: revisar healthchecks de contenedores.
