"""Connect AI LlamaIndex Agent - Build AI-powered data assistants using LlamaIndex and CData Connect AI."""

from .agent import MCPAgent
from .client import MCPClient
from .config import Config

__version__ = "1.0.0"
__all__ = ["MCPAgent", "MCPClient", "Config"]
