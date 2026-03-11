from app.identity_providers.oidc import OIDCProvider


class KeycloakProvider(OIDCProvider):
    provider_key = "keycloak"
