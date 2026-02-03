"""Configuration handling for Connect AI LlamaIndex Agent."""

import os
import base64
from dataclasses import dataclass
from typing import Optional


@dataclass
class Config:
    """Configuration for the Connect AI LlamaIndex Agent.

    Attributes:
        cdata_email: Your CData Connect AI email address
        cdata_pat: Your CData Connect AI Personal Access Token
        mcp_server_url: The MCP server URL (default: https://mcp.cloud.cdata.com/mcp)
        llm_provider: The LLM provider to use ('openai' or 'anthropic')
        openai_api_key: Your OpenAI API key (required if using OpenAI)
        openai_model: The OpenAI model to use (default: gpt-4o)
        anthropic_api_key: Your Anthropic API key (required if using Anthropic)
        anthropic_model: The Anthropic model to use (default: claude-sonnet-4-20250514)
    """

    cdata_email: str
    cdata_pat: str
    mcp_server_url: str = "https://mcp.cloud.cdata.com/mcp"
    llm_provider: str = "openai"
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o"
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-sonnet-4-20250514"

    @classmethod
    def from_env(cls) -> "Config":
        """Create configuration from environment variables.

        Environment variables:
            CDATA_EMAIL: Your CData Connect AI email address (required)
            CDATA_PAT: Your CData Connect AI Personal Access Token (required)
            MCP_SERVER_URL: The MCP server URL (optional)
            LLM_PROVIDER: 'openai' or 'anthropic' (optional, default: openai)
            OPENAI_API_KEY: Your OpenAI API key (required if using OpenAI)
            OPENAI_MODEL: The OpenAI model to use (optional)
            ANTHROPIC_API_KEY: Your Anthropic API key (required if using Anthropic)
            ANTHROPIC_MODEL: The Anthropic model to use (optional)

        Returns:
            Config: Configuration instance

        Raises:
            ValueError: If required environment variables are missing
        """
        cdata_email = os.getenv("CDATA_EMAIL")
        cdata_pat = os.getenv("CDATA_PAT")
        llm_provider = os.getenv("LLM_PROVIDER", "openai").lower()

        missing = []
        if not cdata_email:
            missing.append("CDATA_EMAIL")
        if not cdata_pat:
            missing.append("CDATA_PAT")

        # Check for LLM-specific API keys
        openai_api_key = os.getenv("OPENAI_API_KEY")
        anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

        if llm_provider == "openai" and not openai_api_key:
            missing.append("OPENAI_API_KEY")
        elif llm_provider == "anthropic" and not anthropic_api_key:
            missing.append("ANTHROPIC_API_KEY")

        if missing:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                "Please set these in your .env file or environment."
            )

        return cls(
            cdata_email=cdata_email,
            cdata_pat=cdata_pat,
            mcp_server_url=os.getenv("MCP_SERVER_URL", "https://mcp.cloud.cdata.com/mcp"),
            llm_provider=llm_provider,
            openai_api_key=openai_api_key,
            openai_model=os.getenv("OPENAI_MODEL", "gpt-4o"),
            anthropic_api_key=anthropic_api_key,
            anthropic_model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
        )

    def get_auth_header(self) -> str:
        """Generate the Basic authentication header value.

        Returns:
            str: Base64-encoded authentication string
        """
        credentials = f"{self.cdata_email}:{self.cdata_pat}"
        return base64.b64encode(credentials.encode()).decode()
