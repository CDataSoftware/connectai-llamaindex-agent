"""LlamaIndex Agent for CData Connect AI integration."""

import asyncio
import json
from typing import Any, Callable, Dict, List, Optional

from llama_index.core.agent.workflow import ReActAgent, AgentStream, ToolCallResult
from llama_index.core.tools import FunctionTool
from llama_index.core.workflow import Context

from .client import MCPClient
from .config import Config


DEFAULT_SYSTEM_PROMPT = """You are a helpful data assistant that can query and analyze data from various data sources
connected through CData Connect AI.

When working with data:
1. First explore available catalogs using getCatalogs to understand what data sources are connected
2. Use getSchemas and getTables to understand the structure of each data source
3. Use getColumns to understand the schema of tables before querying
4. Always use fully qualified table names in SQL queries: [Catalog].[Schema].[Table]
5. Use getInstructions to get driver-specific guidance for each data source

Be helpful and provide clear explanations of the data you retrieve."""


class MCPAgent:
    """LlamaIndex-based agent for conversational data access via CData Connect AI.

    This agent enables natural language interactions with data sources connected
    through CData Connect AI's Model Context Protocol (MCP) server.

    Example:
        ```python
        from connectai_llamaindex import MCPAgent, Config

        config = Config.from_env()
        agent = MCPAgent(config)

        # Single query
        response = agent.chat("What data sources are available?")
        print(response)

        # Multi-turn conversation
        agent.chat("Show me the tables in my Google Sheets connection")
        agent.chat("Query the first 5 rows from the account table")

        # Cleanup
        agent.close()
        ```
    """

    def __init__(
        self,
        config: Config,
        system_prompt: Optional[str] = None,
        max_iterations: int = 10,
        verbose: bool = False,
    ):
        """Initialize the LlamaIndex agent.

        Args:
            config: Configuration object with credentials and LLM settings
            system_prompt: Custom system prompt (uses default if not provided)
            max_iterations: Maximum tool calling iterations per query
            verbose: Whether to print agent reasoning steps
        """
        self.config = config
        self.system_prompt = system_prompt or DEFAULT_SYSTEM_PROMPT
        self.max_iterations = max_iterations
        self.verbose = verbose

        # Initialize MCP client
        self._mcp_client = MCPClient(config)

        # Initialize LLM based on provider
        self._llm = self._create_llm()

        # Create tools from MCP
        self._tools = self._create_tools()
        self._tool_functions = self._create_tool_functions()

        # Create the ReAct agent with the new workflow-based API
        self._agent = ReActAgent(
            tools=self._tool_functions,
            llm=self._llm,
            system_prompt=self.system_prompt,
        )

        # Create a persistent context for multi-turn conversations
        self._context = Context(self._agent)

    def _create_llm(self):
        """Create the LLM instance based on configuration."""
        if self.config.llm_provider == "anthropic":
            from llama_index.llms.anthropic import Anthropic

            return Anthropic(
                api_key=self.config.anthropic_api_key,
                model=self.config.anthropic_model,
            )
        else:
            from llama_index.llms.openai import OpenAI

            return OpenAI(
                api_key=self.config.openai_api_key,
                model=self.config.openai_model,
            )

    def _create_tool_functions(self) -> List[Callable]:
        """Create plain Python functions for the new ReActAgent API."""
        functions = []

        # getCatalogs
        def getCatalogs() -> str:
            """Get list of available data source catalogs/connections.
            Returns a CSV-formatted list of all data sources connected to CData Connect AI.
            Call this first to discover what data sources are available.
            """
            return self._mcp_client.get_catalogs()

        functions.append(getCatalogs)

        # getSchemas
        def getSchemas(catalog: str) -> str:
            """Get schemas within a catalog/data source.

            Args:
                catalog: The catalog/data source name (from getCatalogs)

            Returns:
                CSV-formatted list of schemas
            """
            return self._mcp_client.get_schemas(catalog)

        functions.append(getSchemas)

        # getTables
        def getTables(catalog: str, schema_name: str) -> str:
            """Get tables within a schema.

            Args:
                catalog: The catalog/data source name
                schema_name: The schema name (from getSchemas)

            Returns:
                CSV-formatted list of tables
            """
            return self._mcp_client.get_tables(catalog, schema_name)

        functions.append(getTables)

        # getColumns
        def getColumns(catalog: str, schema_name: str, table: str) -> str:
            """Get column metadata for a table including column names and types.

            Args:
                catalog: The catalog/data source name
                schema_name: The schema name
                table: The table name

            Returns:
                CSV-formatted list of columns with metadata
            """
            return self._mcp_client.get_columns(catalog, schema_name, table)

        functions.append(getColumns)

        # queryData
        def queryData(query: str) -> str:
            """Execute a SQL query against connected data sources.

            Args:
                query: SQL query using fully qualified table names in format [Catalog].[Schema].[Table]
                       Example: SELECT * FROM [demo_organization].[GoogleSheets].[account] LIMIT 10

            Returns:
                CSV-formatted query results
            """
            return self._mcp_client.query_data(query)

        functions.append(queryData)

        # getProcedures
        def getProcedures(catalog: str, schema_name: str) -> str:
            """Get stored procedures within a schema.

            Args:
                catalog: The catalog/data source name
                schema_name: The schema name

            Returns:
                CSV-formatted list of procedures
            """
            return self._mcp_client.get_procedures(catalog, schema_name)

        functions.append(getProcedures)

        # getProcedureParameters
        def getProcedureParameters(catalog: str, schema_name: str, procedure: str) -> str:
            """Get parameters for a stored procedure.

            Args:
                catalog: The catalog/data source name
                schema_name: The schema name
                procedure: The procedure name

            Returns:
                CSV-formatted list of parameters
            """
            return self._mcp_client.get_procedure_parameters(catalog, schema_name, procedure)

        functions.append(getProcedureParameters)

        # executeProcedure
        def executeProcedure(
            catalog: str,
            schema_name: str,
            procedure: str,
            parameters: Optional[str] = None,
        ) -> str:
            """Execute a stored procedure.

            Args:
                catalog: The catalog/data source name
                schema_name: The schema name
                procedure: The procedure name
                parameters: JSON string of procedure parameters (optional)

            Returns:
                Procedure execution results
            """
            params = json.loads(parameters) if parameters else None
            return self._mcp_client.execute_procedure(catalog, schema_name, procedure, params)

        functions.append(executeProcedure)

        # getInstructions
        def getInstructions(driver_name: str) -> str:
            """Get driver-specific instructions and best practices for a data source.

            Args:
                driver_name: The driver name (e.g., 'Salesforce', 'GoogleSheets', 'Snowflake')
                            You can find the driver name in the DRIVER column from getCatalogs.

            Returns:
                Text with instructions for working with this data source
            """
            return self._mcp_client.get_instructions(driver_name)

        functions.append(getInstructions)

        return functions

    def _create_tools(self) -> List[FunctionTool]:
        """Create LlamaIndex FunctionTool objects for tool info queries."""
        tools = []

        tool_configs = [
            ("getCatalogs", "Get list of available data source catalogs/connections."),
            ("getSchemas", "Get schemas within a catalog. Requires the catalog name."),
            ("getTables", "Get tables within a schema. Requires catalog and schema names."),
            ("getColumns", "Get column metadata for a table. Requires catalog, schema, and table names."),
            ("queryData", "Execute a SQL query. Use fully qualified table names: [Catalog].[Schema].[Table]."),
            ("getProcedures", "Get stored procedures within a schema."),
            ("getProcedureParameters", "Get parameters for a stored procedure."),
            ("executeProcedure", "Execute a stored procedure."),
            ("getInstructions", "Get driver-specific instructions and best practices."),
        ]

        for name, description in tool_configs:
            tools.append(type("ToolInfo", (), {"metadata": type("Metadata", (), {"name": name, "description": description})()})())

        return tools

    async def _achat(self, message: str) -> str:
        """Async implementation of chat."""
        handler = self._agent.run(message, ctx=self._context)

        response_text = ""

        if self.verbose:
            async for ev in handler.stream_events():
                if isinstance(ev, AgentStream):
                    print(f"{ev.delta}", end="", flush=True)
                elif isinstance(ev, ToolCallResult):
                    print(f"\n[Tool: {ev.tool_name}] Result: {str(ev.tool_output)[:200]}...")

        response = await handler
        return str(response)

    def chat(self, message: str) -> str:
        """Send a message and get a response.

        This method maintains conversation history for multi-turn interactions.

        Args:
            message: The user's message/query

        Returns:
            The agent's response as a string
        """
        return asyncio.run(self._achat(message))

    async def _astream_chat(self, message: str):
        """Async implementation of stream_chat."""
        handler = self._agent.run(message, ctx=self._context)
        async for ev in handler.stream_events():
            if isinstance(ev, AgentStream):
                yield ev.delta
        # Ensure the handler completes
        await handler

    def stream_chat(self, message: str):
        """Send a message and stream the response.

        Args:
            message: The user's message/query

        Yields:
            Response tokens as they are generated
        """

        async def _collect():
            tokens = []
            async for token in self._astream_chat(message):
                tokens.append(token)
            return tokens

        return asyncio.run(_collect())

    def clear_history(self) -> None:
        """Clear conversation history to start fresh."""
        # Create a new context to clear conversation history
        self._context = Context(self._agent)

    def get_available_tools(self) -> List[str]:
        """Get list of available tool names.

        Returns:
            List of tool names that can be used by the agent
        """
        return [tool.metadata.name for tool in self._tools]

    def get_tool_info(self, tool_name: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific tool.

        Args:
            tool_name: Name of the tool

        Returns:
            Dictionary with tool metadata or None if not found
        """
        for tool in self._tools:
            if tool.metadata.name == tool_name:
                return {
                    "name": tool.metadata.name,
                    "description": tool.metadata.description,
                }
        return None

    def close(self) -> None:
        """Close the agent and release resources."""
        self._mcp_client.close()

    def __enter__(self) -> "MCPAgent":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit with cleanup."""
        self.close()
