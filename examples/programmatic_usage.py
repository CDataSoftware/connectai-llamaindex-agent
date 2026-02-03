#!/usr/bin/env python3
"""Programmatic usage example for the Connect AI LlamaIndex Agent.

This example demonstrates how to use the agent programmatically
for automated data queries and analysis.

Usage:
    1. Set up your environment variables in a .env file
    2. Run: python programmatic_usage.py
"""

from dotenv import load_dotenv

from connectai_llamaindex import MCPAgent, MCPClient, Config


def example_agent_usage():
    """Example of using the high-level MCPAgent."""
    print("=" * 60)
    print("Example 1: Using MCPAgent for conversational queries")
    print("=" * 60)

    config = Config.from_env()

    with MCPAgent(config) as agent:
        # Discover data sources
        print("\n1. Discovering available data sources...")
        response = agent.chat("What data sources are available?")
        print(f"Response: {response}\n")

        # You can continue the conversation with context
        print("2. Following up on the data sources...")
        response = agent.chat("Tell me more about the first data source you mentioned.")
        print(f"Response: {response}\n")


def example_client_usage():
    """Example of using the low-level MCPClient for direct tool access."""
    print("=" * 60)
    print("Example 2: Using MCPClient for direct tool access")
    print("=" * 60)

    config = Config.from_env()

    with MCPClient(config) as client:
        # List available tools
        print("\n1. Available MCP tools:")
        tools = client.list_tools()
        for tool in tools:
            print(f"   - {tool['name']}: {tool.get('description', 'No description')[:60]}...")

        # Get catalogs
        print("\n2. Getting available catalogs...")
        catalogs = client.get_catalogs()
        print(f"Catalogs:\n{catalogs}")


def example_custom_system_prompt():
    """Example of using a custom system prompt."""
    print("=" * 60)
    print("Example 3: Using a custom system prompt")
    print("=" * 60)

    config = Config.from_env()

    custom_prompt = """You are a data analyst assistant specialized in sales analytics.
When analyzing data:
1. Always provide statistical summaries when relevant
2. Suggest visualizations that would help understand the data
3. Point out any anomalies or interesting patterns
4. Use fully qualified table names: [Catalog].[Schema].[Table]
"""

    with MCPAgent(config, system_prompt=custom_prompt) as agent:
        response = agent.chat("What data sources do I have access to for sales analysis?")
        print(f"\nResponse: {response}")


def main():
    """Run all examples."""
    load_dotenv()

    try:
        # Run examples
        example_client_usage()
        print("\n")
        example_agent_usage()
        print("\n")
        example_custom_system_prompt()

    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please set up your .env file with required credentials.")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
