from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "GovFuel API"
    app_env: str = "development"
    app_timezone: str = "America/Santo_Domingo"

    database_url: str = "postgresql://postgres:postgres@db:5432/govfuel"
    redis_url: str = "redis://redis:6379/0"
    kafka_bootstrap_servers: str = "kafka:9092"

    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60 * 24
    algorithm: str = "HS256"
    cors_origins: str = "http://localhost:5173"
    allowed_hosts: str = "localhost,127.0.0.1"

    rate_limit_enabled: bool = True
    rate_limit_requests: int = 120
    rate_limit_window_seconds: int = 60

    uploads_dir: str = "uploads"
    uploads_base_url: str = "/uploads"
    storage_provider: str = "local"
    storage_bucket: str = ""

    auth_provider_mode: str = "local"  # local|hybrid|external
    oidc_enabled: bool = False
    oidc_issuer_url: str = ""
    oidc_client_id: str = ""
    oidc_client_secret: str = ""
    oidc_authorize_url: str = ""
    oidc_token_url: str = ""
    oidc_userinfo_url: str = ""
    oidc_scopes: str = "openid profile email"

    sso_azure_ad_enabled: bool = False
    sso_keycloak_enabled: bool = False

    export_output_dir: str = "/app/exports"

    pilot_institution_name: str = "Institucion Piloto"
    pilot_branding_title: str = "GovFuel Republica Dominicana"


settings = Settings()
