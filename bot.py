"""Optional Neonize WhatsApp ingress adapter.

Neonize versions differ in event names and login helpers, so the adapter keeps
all dependency-specific wiring in this file. The business agent remains testable
without a phone through simulate_chat.py.
"""
from __future__ import annotations

import os

from dotenv import load_dotenv

from agent import build_agent


def main() -> None:
    """Start a Neonize client when the optional package is installed."""
    load_dotenv()
    try:
        from neonize.client import NewClient
        from neonize.events import MessageEv
    except ImportError as exc:
        raise RuntimeError("Install neonize and configure the WhatsApp session before running bot.py") from exc

    agent = build_agent()
    client = NewClient(os.getenv("NEONIZE_SESSION", "whatsapp-agent"))

    @client.event(MessageEv)
    def on_message(event: MessageEv) -> None:
        """Handle an inbound text message and reply in the same WhatsApp chat."""
        message = getattr(event, "message", None)
        text = getattr(message, "conversation", "") if message else ""
        sender = str(getattr(event, "chat", getattr(event, "sender", "unknown")))
        if text:
            answer = agent.reply(sender, text)
            client.send_message(sender, answer)

    print("Neonize bot is running; scan the QR code shown by the client.")
    client.connect()


if __name__ == "__main__":
    main()
