from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str
    database_url: str = "sqlite:///papertrail.db"
    arxiv_base_url: str = "http://export.arxiv.org/api/query"
    digest_hour: int = 8  # Send digest at 8 AM
    max_papers_per_fetch: int = 20
    summary_model: str = "claude-sonnet-4-20250514"

    model_config = {"env_file": ".env"}


settings = Settings()  # type: ignore[call-arg]
