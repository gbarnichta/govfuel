# Seguridad de GovFuel

Controles aplicados en Fase 7:

- autenticación JWT con RBAC
- rate limiting para protección de abuso
- auditoría de acciones administrativas
- tabla `security_events` para trazabilidad operativa
- cabeceras de seguridad HTTP
- separación de configuración por ambiente

Preparación adicional:

- integración SSO institucional (OIDC/OAuth2)
- soporte híbrido (login local + federado)
- base para MFA en administradores
