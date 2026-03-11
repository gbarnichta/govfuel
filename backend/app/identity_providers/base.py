from dataclasses import dataclass


@dataclass
class IdentityProviderConfig:
    name: str
    enabled: bool
    authorize_url: str
    client_id: str
    scope: str


class IdentityProvider:
    provider_key = "base"

    def __init__(self, config: IdentityProviderConfig):
        self.config = config

    def login_url(self, redirect_uri: str, state: str) -> str:
        raise NotImplementedError

    def describe(self) -> dict:
        return {
            "provider": self.provider_key,
            "nombre": self.config.name,
            "habilitado": self.config.enabled,
        }
