# Troubleshooting

## Error de migraciones

- Ejecutar dentro de backend:
```bash
alembic upgrade head
```
- Revisar versión actual:
```bash
alembic current
```

## Frontend sin datos

- Verificar `VITE_API_URL`.
- Confirmar token JWT en `localStorage`.
- Revisar errores de red en consola del navegador.

## Kafka/Redis no disponibles

El sistema mantiene arranque local, pero el endpoint `/health/ready` reportará estado degradado.
