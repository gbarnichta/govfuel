import secrets

from app.core.config import settings
from app.identity_providers import (
    AzureADProvider,
    IdentityProvider,
    IdentityProviderConfig,
    KeycloakProvider,
    LocalAuthProvider,
    OIDCProvider,
)


def _provider_config(name: str) -> IdentityProviderConfig:
    return IdentityProviderConfig(
        name=name,
        enabled=settings.oidc_enabled,
        authorize_url=settings.oidc_authorize_url,
        client_id=settings.oidc_client_id,
        scope=settings.oidc_scopes,
    )


def get_configured_providers() -> list[IdentityProvider]:
    providers: list[IdentityProvider] = [
        LocalAuthProvider(
            IdentityProviderConfig(
                name="Acceso local",
                enabled=True,
                authorize_url="",
                client_id="local",
                scope="",
            )
        )
    ]

    if settings.oidc_enabled and settings.auth_provider_mode in {"hybrid", "external"}:
        providers.append(OIDCProvider(_provider_config("OpenID Connect")))

    if settings.sso_azure_ad_enabled:
        providers.append(AzureADProvider(_provider_config("Azure AD")))

    if settings.sso_keycloak_enabled:
        providers.append(KeycloakProvider(_provider_config("Keycloak")))

    return providers


def list_provider_metadata() -> list[dict]:
    return [provider.describe() for provider in get_configured_providers()]


def build_login_url(provider_key: str, redirect_uri: str) -> str:
    provider = next((item for item in get_configured_providers() if item.provider_key == provider_key), None)
    if provider is None:
        raise ValueError("Proveedor de identidad no configurado")

    state = secrets.token_urlsafe(20)
    return provider.login_url(redirect_uri, state)
