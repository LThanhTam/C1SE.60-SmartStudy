import os
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mcp_host: str = Field(default="127.0.0.1", alias="MCP_HOST")
    mcp_port: int = Field(default=3080, alias="MCP_PORT")
    
    mcp_auth_mode: str = Field(default="none", alias="MCP_AUTH_MODE")
    bearer_token: Optional[str] = Field(default=None, alias="BEARER_TOKEN")
    
    max_file_read_mb: int = Field(default=50, alias="MAX_FILE_READ_MB")
    max_command_output_mb: int = Field(default=10, alias="MAX_COMMAND_OUTPUT_MB")
    command_timeout_seconds: int = Field(default=120, alias="COMMAND_TIMEOUT_SECONDS")
    
    allowed_roots: str = Field(default="", alias="ALLOWED_ROOTS")
    
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    audit_log_enabled: bool = Field(default=True, alias="AUDIT_LOG_ENABLED")
    audit_log_file: str = Field(default="logs/audit.jsonl", alias="AUDIT_LOG_FILE")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    def get_allowed_roots_list(self) -> List[str]:
        if not self.allowed_roots or not self.allowed_roots.strip():
            return []
        return [r.strip() for r in self.allowed_roots.split(",") if r.strip()]

    def validate_security(self) -> None:
        if self.mcp_auth_mode.lower() == "none":
            if self.mcp_host not in ("127.0.0.1", "localhost", "::1"):
                raise ValueError(
                    "Security Risk: MCP_AUTH_MODE='none' is only allowed when binding to 127.0.0.1. "
                    "For external network binding, configure authentication ('bearer' or 'oauth')."
                )


settings = Settings()
