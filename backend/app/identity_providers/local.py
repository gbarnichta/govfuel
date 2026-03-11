from app.identity_providers.base import IdentityProvider


class LocalAuthProvider(IdentityProvider):
    provider_key = "local"

    def login_url(self, redirect_uri: str, state: str) -> str:
        return f"{redirect_uri}?modo=local&state={state}"
