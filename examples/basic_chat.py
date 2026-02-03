#!/usr/bin/env python3
"""Basic interactive chat example using the Connect AI LlamaIndex Agent.

This example demonstrates how to create an interactive chat session
for querying data sources connected through CData Connect AI.

Usage:
    1. Set up your environment variables in a .env file:
       OPENAI_API_KEY=your_openai_api_key
       CDATA_EMAIL=your_cdata_email
       CDATA_PAT=your_cdata_personal_access_token

    2. Run the script:
       python basic_chat.py

Commands:
    - Type your questions to interact with your data
    - Type 'quit' or 'exit' to end the session
    - Type 'clear' to reset conversation history
    - Type 'tools' to list available tools
"""

import sys

from dotenv import load_dotenv

from connectai_llamaindex import MCPAgent, Config


def main():
    """Run the interactive chat session."""
    # Load environment variables from .env file
    load_dotenv()

    # Create configuration from environment
    try:
        config = Config.from_env()
    except ValueError as e:
        print(f"Configuration error: {e}")
        print("\nPlease create a .env file with the following variables:")
        print("  OPENAI_API_KEY=your_openai_api_key")
        print("  CDATA_EMAIL=your_cdata_email")
        print("  CDATA_PAT=your_cdata_personal_access_token")
        print("\nOr for Anthropic:")
        print("  LLM_PROVIDER=anthropic")
        print("  ANTHROPIC_API_KEY=your_anthropic_api_key")
        sys.exit(1)

    print("=" * 60)
    print("CData Connect AI - LlamaIndex Chat Assistant")
    print("=" * 60)
    print("\nConnecting to CData Connect AI...")

    try:
        with MCPAgent(config, verbose=False) as agent:
            print("Connected! Available tools:", ", ".join(agent.get_available_tools()))
            print("\nYou can now ask questions about your connected data sources.")
            print("Type 'quit' to exit, 'clear' to reset history, 'tools' to list tools.\n")

            while True:
                try:
                    user_input = input("You: ").strip()
                except EOFError:
                    break

                if not user_input:
                    continue

                if user_input.lower() in ("quit", "exit"):
                    print("Goodbye!")
                    break

                if user_input.lower() == "clear":
                    agent.clear_history()
                    print("Conversation history cleared.\n")
                    continue

                if user_input.lower() == "tools":
                    print("\nAvailable tools:")
                    for tool_name in agent.get_available_tools():
                        info = agent.get_tool_info(tool_name)
                        print(f"  - {tool_name}: {info['description']}")
                    print()
                    continue

                try:
                    response = agent.chat(user_input)
                    print(f"\nAssistant: {response}\n")
                except Exception as e:
                    print(f"\nError: {e}\n")

    except KeyboardInterrupt:
        print("\n\nSession interrupted. Goodbye!")
    except Exception as e:
        print(f"\nFailed to connect: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
