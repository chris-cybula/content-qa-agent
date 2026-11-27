# Settings
# Typed settings from api/.env and env vars; api/.env wins, and Claude is pinned to api.anthropic.com.

import json
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, PydanticBaseSettingsSource, SettingsConfigDict

API_DIR = Path(__file__).resolve().parent.parent

ENV_FILE = API_DIR / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    anthropic_api_key: SecretStr | None = None

    claude_api_url: str = "https://api.anthropic.com"

    claude_monthly_budget_usd: Decimal = Decimal("3")

    claude_max_tokens_limit: int = 8192

    claude_requests_per_minute: int = 10

    claude_timeout_seconds: float = 120.0

    ollama_url: str = "http://localhost:11434"

    ollama_timeout_seconds: float = 600.0

    ollama_context_tokens: int = 8192

    database_url: str = "postgresql+asyncpg://qa:qa@localhost:5432/content_qa"

    max_pages: int = 50

    http_timeout_seconds: float = 10.0

    crawl_concurrency: int = 4

    check_external_links: bool = False

    allow_private_addresses: bool = False

    api_allowed_hosts: tuple[str, ...] = ("localhost", "127.0.0.1", "::1")

    langfuse_public_key: str | None = None

    langfuse_secret_key: SecretStr | None = None

    langfuse_otel_url: str = "https://cloud.langfuse.com/api/public/otel"

    langfuse_trace_content: bool = True

    brand_guide_file: Path | None = None

    brand_guides: Annotated[dict[str, Path], NoDecode] = Field(default_factory=dict)

    @field_validator("brand_guide_file", mode="before")
    @classmethod
    def empty_means_no_guide(cls, value: Any) -> Any:
        return None if value == "" else value

    @field_validator("brand_guides", mode="before")
    @classmethod
    def guides_from_json(cls, value: Any) -> Any:
        if isinstance(value, str):
            return json.loads(value) if value.strip() else {}
        return value

    def anthropic_key(self) -> str | None:
        key = self.anthropic_api_key.get_secret_value() if self.anthropic_api_key else ""
        return key or None

    def site_brand_guide(self, sitemap_url: str | None) -> Path | None:
        sitemap_path = urlsplit(sitemap_url).path if sitemap_url else ""
        prefixes = [prefix for prefix in self.brand_guides if sitemap_path.startswith(prefix)]
        return self.brand_guides[max(prefixes, key=len)] if prefixes else None

    def brand_guide_path(self, sitemap_url: str | None = None) -> Path | None:
        chosen = self.site_brand_guide(sitemap_url) or self.brand_guide_file
        if chosen is None:
            return None
        return chosen if chosen.is_absolute() else API_DIR / chosen

    def read_brand_guide(self, sitemap_url: str | None = None) -> str | None:
        path = self.brand_guide_path(sitemap_url)
        return None if path is None else path.read_text(encoding="utf-8")

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        return init_settings, dotenv_settings, env_settings, file_secret_settings


@lru_cache
def get_settings() -> Settings:
    return Settings()
