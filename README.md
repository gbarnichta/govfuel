# GovFuel

Plataforma GovTech para control de combustible institucional en República Dominicana.

## Arranque local

```bash
docker compose up --build
```

## URLs locales

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- OpenAPI: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Readiness: http://localhost:8000/health/ready

## Credenciales demo

- Administrador: `admin@govfuel.com` / `admin123`
- Operador: `operador@govfuel.gob.do` / `operator123`

## Capacidades destacadas (hasta Fase 7 base)

- autenticación JWT + RBAC
- autorización y transacciones de combustible
- fraude síncrono/asíncrono (base)
- auditoría operativa
- control institucional (base)
- centro de monitoreo operativo
- dashboard nacional
- preparación SSO institucional (OIDC/OAuth2)
- rate limiting y eventos de seguridad
- base de infraestructura cloud (`infra/`)
- documentación para licitación (`docs/government/`)

## Documentación clave

- Arquitectura cloud: `docs/architecture/cloud-architecture.md`
- Estrategia de escalamiento: `docs/scaling-strategy.md`
- Documentos gubernamentales: `docs/government/`
- Pruebas de carga: `loadtests/`

El backend ejecuta migraciones Alembic y siembra datos demo al iniciar.
