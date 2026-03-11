from app.identity_providers.oidc import OIDCProvider


class AzureADProvider(OIDCProvider):
    provider_key = "azure_ad"
