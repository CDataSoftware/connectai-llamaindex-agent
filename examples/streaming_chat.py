#!/usr/bin/env python3
"""Streaming chat example using the Connect AI LlamaIndex Agent.

This example demonstrates how to stream responses token-by-token
for a more interactive user experience.

Usage:
    1. Set up your environment variables in a .env file
    2. Run: python streaming_chat.py
"""

import sys

from dotenv import load_dotenv

from connectai_llamaindex import MCPAgent, Config


def main():
    """Run the streaming chat session."""
    load_dotenv()

    try:
        config = Config.from_env()
    except ValueError as e:
        print(f"Configuration error: {e}")
        sys.exit(1)

    print("CData Connect AI - Streaming Chat")
    print("=" * 40)

    try:
        with MCPAgent(config, verbose=False) as agent:
            print("Connected! Type 'quit' to exit.\n")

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

                print("Assistant: ", end="", flush=True)
                try:
                    response = agent.stream_chat(user_input)
                    for token in response.response_gen:
                        print(token, end="", flush=True)
                    print("\n")
                except Exception as e:
                    print(f"\nError: {e}\n")

    except KeyboardInterrupt:
        print("\n\nSession interrupted. Goodbye!")
    except Exception as e:
        print(f"\nFailed to connect: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
