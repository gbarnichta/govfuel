from urllib.parse import urlencode

from app.identity_providers.base import IdentityProvider


class OIDCProvider(IdentityProvider):
    provider_key = "oidc"

    def login_url(self, redirect_uri: str, state: str) -> str:
        query = urlencode(
            {
                "client_id": self.config.client_id,
                "response_type": "code",
                "scope": self.config.scope,
                "redirect_uri": redirect_uri,
                "state": state,
            }
        )
        return f"{self.config.authorize_url}?{query}"
