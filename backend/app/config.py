from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    llm_provider: str = "mock"
    anthropic_api_key: str = ""
    openai_api_key: str = ""

    regulation_source_url: str = "https://www.ontario.ca/document/ontario-fishing-regulations-summary"
    fmz_source_url: str = "https://geohub.lio.gov.on.ca/datasets/fisheries-management-zone"
    bmz_source_url: str = "https://geohub.lio.gov.on.ca/datasets/mnrf::bait-management-zones/about"
    fmz_geojson_download_url: str = ""
    bmz_geojson_download_url: str = ""
    open_meteo_base_url: str = "https://api.open-meteo.com/v1/forecast"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")


settings = Settings()
