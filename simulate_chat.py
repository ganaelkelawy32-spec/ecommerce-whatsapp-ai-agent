"""Interactive terminal simulator for the WhatsApp agent."""
from __future__ import annotations

import os

from dotenv import load_dotenv

from agent import build_agent


def main() -> None:
    """Read messages from stdin and keep a session for one simulated phone."""
    load_dotenv()
    customer_id = input("Customer/WhatsApp ID [demo-user]: ").strip() or "demo-user"
    agent = build_agent()
    print("Type a message, or 'exit' to quit.")
    while True:
        message = input("You: ").strip()
        if message.lower() in {"exit", "quit"}:
            break
        if message:
            print(f"Agent: {agent.reply(customer_id, message)}")


if __name__ == "__main__":
    main()
