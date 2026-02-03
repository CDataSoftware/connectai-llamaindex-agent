#!/usr/bin/env python3
"""Example: Querying across multiple data sources.

This example demonstrates how to analyze data across multiple
connected data sources using natural language.

Usage:
    python multi_source_query.py
"""

import sys

from dotenv import load_dotenv

from connectai_llamaindex import MCPAgent, Config


def main():
    """Query across multiple data sources."""
    load_dotenv()

    try:
        config = Config.from_env()
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)

    print("CData Connect AI - Multi-Source Analysis")
    print("=" * 45)

    with MCPAgent(config, verbose=True) as agent:
        # Discover all data sources
        print("\n1. Discovering all connected data sources...")
        response = agent.chat(
            "List all available data sources with their schemas and tables. "
            "Give me a comprehensive overview of what data I have access to."
        )
        print(f"\n{response}\n")

        # Analyze relationships
        print("2. Analyzing potential data relationships...")
        response = agent.chat(
            "Based on the available tables, what kinds of analysis could I do? "
            "Are there any tables that might be related to each other "
            "(e.g., by customer ID, date, or other common fields)?"
        )
        print(f"\n{response}\n")

        # Example cross-source query
        print("3. Performing sample queries...")
        response = agent.chat(
            "Query a sample of data from each available data source. "
            "Show me 3 rows from each to understand the data structure."
        )
        print(f"\n{response}\n")


if __name__ == "__main__":
    main()
