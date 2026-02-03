"""MCP Client for CData Connect AI integration."""

import json
from typing import Any, Dict, List, Optional

import httpx

from .config import Config


class MCPClient:
    """Low-level client for interacting with CData Connect AI MCP server.

    This client provides direct access to MCP tools for querying and exploring
    data sources connected through CData Connect AI.

    Example:
        ```python
        from connectai_llamaindex import MCPClient, Config

        config = Config.from_env()
        with MCPClient(config) as client:
            # List available tools
            tools = client.list_tools()

            # Query data
            result = client.query_data("SELECT * FROM [Catalog].[Schema].[Table] LIMIT 10")
        ```
    """

    def __init__(self, config: Config):
        """Initialize the MCP client.

        Args:
            config: Configuration object with credentials and settings
        """
        self.config = config
        self._tools: Optional[List[Dict[str, Any]]] = None
        self._client = httpx.Client(
            headers={
                "Authorization": f"Basic {config.get_auth_header()}",
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "User-Agent": "connectai-llamaindex-agent/1.0.0",
            },
            timeout=60.0,
        )

    def __enter__(self) -> "MCPClient":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit with cleanup."""
        self.close()

    def close(self) -> None:
        """Close the HTTP client and release resources."""
        self._client.close()

    def _parse_sse_response(self, response: httpx.Response) -> Dict[str, Any]:
        """Parse a Server-Sent Events response.

        Args:
            response: The HTTP response object

        Returns:
            Parsed JSON data from the SSE response
        """
        text = response.text
        for line in text.split("\n"):
            if line.startswith("data: "):
                data = line[6:]  # Remove 'data: ' prefix
                if data.strip():
                    return json.loads(data)
        return {}

    def list_tools(self) -> List[Dict[str, Any]]:
        """List all available MCP tools.

        Returns:
            List of tool definitions with name, description, and input schema

        Raises:
            httpx.HTTPError: If the request fails
        """
        if self._tools is not None:
            return self._tools

        response = self._client.post(
            self.config.mcp_server_url,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/list",
            },
        )
        response.raise_for_status()

        data = self._parse_sse_response(response)
        self._tools = data.get("result", {}).get("tools", [])
        return self._tools

    def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> str:
        """Call an MCP tool by name.

        Args:
            name: The tool name to call
            arguments: Optional arguments to pass to the tool

        Returns:
            The tool result as a string (typically CSV or JSON formatted)

        Raises:
            httpx.HTTPError: If the request fails
        """
        response = self._client.post(
            self.config.mcp_server_url,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": name,
                    "arguments": arguments or {},
                },
            },
        )
        response.raise_for_status()

        data = self._parse_sse_response(response)
        result = data.get("result", {})

        # Extract content from the result
        content = result.get("content", [])
        if content and isinstance(content, list):
            # Return the text content
            texts = [item.get("text", "") for item in content if item.get("type") == "text"]
            return "\n".join(texts)

        return json.dumps(result)

    def get_catalogs(self) -> str:
        """Get list of available data source catalogs.

        Returns:
            CSV-formatted list of catalogs
        """
        return self.call_tool("getCatalogs")

    def get_schemas(self, catalog: str) -> str:
        """Get schemas within a catalog.

        Args:
            catalog: The catalog name

        Returns:
            CSV-formatted list of schemas
        """
        return self.call_tool("getSchemas", {"catalogName": catalog})

    def get_tables(self, catalog: str, schema: str) -> str:
        """Get tables within a schema.

        Args:
            catalog: The catalog name
            schema: The schema name

        Returns:
            CSV-formatted list of tables
        """
        return self.call_tool("getTables", {"catalogName": catalog, "schemaName": schema})

    def get_columns(self, catalog: str, schema: str, table: str) -> str:
        """Get columns for a table.

        Args:
            catalog: The catalog name
            schema: The schema name
            table: The table name

        Returns:
            CSV-formatted list of columns with metadata
        """
        return self.call_tool("getColumns", {"catalogName": catalog, "schemaName": schema, "tableName": table})

    def query_data(self, query: str) -> str:
        """Execute a SQL query against connected data sources.

        Args:
            query: SQL query using fully qualified table names
                   Format: [Catalog].[Schema].[Table]

        Returns:
            CSV-formatted query results
        """
        return self.call_tool("queryData", {"query": query})

    def get_procedures(self, catalog: str, schema: str) -> str:
        """Get stored procedures within a schema.

        Args:
            catalog: The catalog name
            schema: The schema name

        Returns:
            CSV-formatted list of procedures
        """
        return self.call_tool("getProcedures", {"catalogName": catalog, "schemaName": schema})

    def get_procedure_parameters(self, catalog: str, schema: str, procedure: str) -> str:
        """Get parameters for a stored procedure.

        Args:
            catalog: The catalog name
            schema: The schema name
            procedure: The procedure name

        Returns:
            CSV-formatted list of parameters
        """
        return self.call_tool(
            "getProcedureParameters",
            {"catalogName": catalog, "schemaName": schema, "procedureName": procedure},
        )

    def execute_procedure(
        self, catalog: str, schema: str, procedure: str, parameters: Optional[Dict[str, Any]] = None
    ) -> str:
        """Execute a stored procedure.

        Args:
            catalog: The catalog name
            schema: The schema name
            procedure: The procedure name
            parameters: Optional procedure parameters

        Returns:
            Procedure execution results
        """
        args = {"catalogName": catalog, "schemaName": schema, "procedureName": procedure}
        if parameters:
            args["parameters"] = parameters
        return self.call_tool("executeProcedure", args)

    def get_instructions(self, driver_name: str) -> str:
        """Get driver-specific instructions and best practices.

        Args:
            driver_name: The driver name (e.g., 'Salesforce', 'GoogleSheets')

        Returns:
            Text with instructions for working with this data source
        """
        return self.call_tool("getInstructions", {"driverName": driver_name})
