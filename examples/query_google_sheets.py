#!/usr/bin/env python3
"""Example: Querying Google Sheets data through Connect AI.

This example demonstrates how to connect to and query Google Sheets
data using the LlamaIndex agent.

Prerequisites:
    1. A Google Sheets connection configured in CData Connect AI
    2. Environment variables set up in .env file

Usage:
    python query_google_sheets.py
"""

import sys

from dotenv import load_dotenv

from connectai_llamaindex import MCPAgent, Config


def main():
    """Query Google Sheets data."""
    load_dotenv()

    try:
        config = Config.from_env()
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)

    print("CData Connect AI - Google Sheets Example")
    print("=" * 45)

    with MCPAgent(config, verbose=True) as agent:
        # Step 1: Find Google Sheets catalog
        print("\n1. Finding Google Sheets connection...")
        response = agent.chat(
            "List all available data sources. "
            "Is there a Google Sheets connection?"
        )
        print(f"\n{response}\n")

        # Step 2: Explore the sheets
        print("2. Exploring available sheets...")
        response = agent.chat(
            "What tables/sheets are available in the Google Sheets connection? "
            "List them with their schemas."
        )
        print(f"\n{response}\n")

        # Step 3: Query data
        print("3. Querying sample data...")
        response = agent.chat(
            "Query the first 10 rows from any available sheet. "
            "Show me what data is there."
        )
        print(f"\n{response}\n")


if __name__ == "__main__":
    main()
