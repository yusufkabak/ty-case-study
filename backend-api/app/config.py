from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="APP_", env_file=".env", extra="ignore")

    # Flask
    env: str = Field(default="prod")
    log_level: str = Field(default="INFO")

    # Kafka common
    kafka_bootstrap_servers: str = Field(..., description="host1:9092,host2:9092")
    kafka_security_protocol: str = Field(default="PLAINTEXT")  # PLAINTEXT / SASL_PLAINTEXT / SASL_SSL
    kafka_sasl_mechanism: str | None = Field(default=None)     # PLAIN / SCRAM-SHA-512
    kafka_sasl_username: str | None = Field(default=None)
    kafka_sasl_password: str | None = Field(default=None)

    # TLS (SASL_SSL)
    kafka_ssl_ca_location: str | None = Field(default=None)
    kafka_ssl_certificate_location: str | None = Field(default=None)
    kafka_ssl_key_location: str | None = Field(default=None)
    kafka_ssl_key_password: str | None = Field(default=None)

    # Timeouts
    kafka_admin_timeout_s: int = Field(default=10)
    kafka_request_timeout_ms: int = Field(default=10000)

settings = Settings()
