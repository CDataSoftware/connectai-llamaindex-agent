"""Tests for configuration module."""

import os
import pytest
from connectai_llamaindex import Config


class TestConfig:
    """Test cases for Config class."""

    def test_config_from_values(self):
        """Test creating config with explicit values."""
        config = Config(
            cdata_email="test@example.com",
            cdata_pat="test_pat",
            openai_api_key="test_openai_key",
        )
        assert config.cdata_email == "test@example.com"
        assert config.cdata_pat == "test_pat"
        assert config.openai_api_key == "test_openai_key"
        assert config.llm_provider == "openai"
        assert config.openai_model == "gpt-4o"

    def test_config_defaults(self):
        """Test default configuration values."""
        config = Config(
            cdata_email="test@example.com",
            cdata_pat="test_pat",
        )
        assert config.mcp_server_url == "https://mcp.cloud.cdata.com/mcp"
        assert config.llm_provider == "openai"
        assert config.openai_model == "gpt-4o"
        assert config.anthropic_model == "claude-sonnet-4-20250514"

    def test_auth_header(self):
        """Test authentication header generation."""
        config = Config(
            cdata_email="user@example.com",
            cdata_pat="secret_token",
        )
        # Base64 of "user@example.com:secret_token"
        expected = "dXNlckBleGFtcGxlLmNvbTpzZWNyZXRfdG9rZW4="
        assert config.get_auth_header() == expected

    def test_from_env_missing_cdata_email(self, monkeypatch):
        """Test error when CDATA_EMAIL is missing."""
        monkeypatch.delenv("CDATA_EMAIL", raising=False)
        monkeypatch.setenv("CDATA_PAT", "test")
        monkeypatch.setenv("OPENAI_API_KEY", "test")

        with pytest.raises(ValueError, match="CDATA_EMAIL"):
            Config.from_env()

    def test_from_env_missing_cdata_pat(self, monkeypatch):
        """Test error when CDATA_PAT is missing."""
        monkeypatch.setenv("CDATA_EMAIL", "test@example.com")
        monkeypatch.delenv("CDATA_PAT", raising=False)
        monkeypatch.setenv("OPENAI_API_KEY", "test")

        with pytest.raises(ValueError, match="CDATA_PAT"):
            Config.from_env()

    def test_from_env_missing_openai_key(self, monkeypatch):
        """Test error when OPENAI_API_KEY is missing for OpenAI provider."""
        monkeypatch.setenv("CDATA_EMAIL", "test@example.com")
        monkeypatch.setenv("CDATA_PAT", "test")
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        monkeypatch.delenv("LLM_PROVIDER", raising=False)

        with pytest.raises(ValueError, match="OPENAI_API_KEY"):
            Config.from_env()

    def test_from_env_anthropic_provider(self, monkeypatch):
        """Test configuration with Anthropic provider."""
        monkeypatch.setenv("CDATA_EMAIL", "test@example.com")
        monkeypatch.setenv("CDATA_PAT", "test")
        monkeypatch.setenv("LLM_PROVIDER", "anthropic")
        monkeypatch.setenv("ANTHROPIC_API_KEY", "test_anthropic_key")

        config = Config.from_env()
        assert config.llm_provider == "anthropic"
        assert config.anthropic_api_key == "test_anthropic_key"

    def test_from_env_success(self, monkeypatch):
        """Test successful configuration from environment."""
        monkeypatch.setenv("CDATA_EMAIL", "test@example.com")
        monkeypatch.setenv("CDATA_PAT", "test_pat")
        monkeypatch.setenv("OPENAI_API_KEY", "test_openai_key")
        monkeypatch.setenv("OPENAI_MODEL", "gpt-4")

        config = Config.from_env()
        assert config.cdata_email == "test@example.com"
        assert config.cdata_pat == "test_pat"
        assert config.openai_api_key == "test_openai_key"
        assert config.openai_model == "gpt-4"
