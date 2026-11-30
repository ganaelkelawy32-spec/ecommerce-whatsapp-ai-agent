"""Gemini-powered, zero-hallucination shopping agent."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List

from google import genai
from google.genai import types

import tools


@dataclass
class Session:
    """Conversation memory isolated by WhatsApp phone/customer id."""
    history: List[types.Content] = field(default_factory=list)


class ShoppingAgent:
    """Run Gemini function calling against the real store API."""

    def __init__(self) -> None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is required to run the AI agent")
        self.client = genai.Client(api_key=api_key, http_options=types.HttpOptions(api_version="v1beta"))
        self.model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.sessions: Dict[str, Session] = {}
        self.function_map: Dict[str, Callable[..., Any]] = {
            name: getattr(tools, name) for name in (
                "list_categories", "search_products", "get_product_details", "get_customer_cart",
                "add_item_to_cart", "remove_cart_item", "clear_customer_cart", "checkout_cart",
                "track_order", "cancel_order",
            )
        }
        self.tool_declarations = [types.Tool(function_declarations=[self._schema(name, fn) for name, fn in self.function_map.items()])]
        self.system = types.Content(role="user", parts=[types.Part(text=(
            "You are a bilingual WhatsApp store agent. Reply in the customer's language. "
            "ZERO HALLUCINATION: never state price, stock, cart totals, or order status without calling the relevant tool. "
            "You may call multiple tools in one turn and must complete the sequence when requested. "
            "Use bold for important prices/order numbers, avoid excessive emojis, and never expose internal tool details."
        ))])

    @staticmethod
    def _schema(name: str, fn: Callable[..., Any]) -> types.FunctionDeclaration:
        """Build a Gemini declaration from the function signature and annotations."""
        schemas: Dict[str, Dict[str, Any]] = {
            "list_categories": {"type": "OBJECT", "properties": {}},
            "search_products": {"type": "OBJECT", "properties": {"keyword": {"type": "STRING"}, "category_id": {"type": "INTEGER", "nullable": True}, "in_stock_only": {"type": "BOOLEAN"}}},
            "get_product_details": {"type": "OBJECT", "properties": {"product_id": {"type": "INTEGER"}}, "required": ["product_id"]},
            "get_customer_cart": {"type": "OBJECT", "properties": {"customer_name": {"type": "STRING"}}, "required": ["customer_name"]},
            "add_item_to_cart": {"type": "OBJECT", "properties": {"customer_name": {"type": "STRING"}, "product_id": {"type": "INTEGER"}, "quantity": {"type": "INTEGER"}}, "required": ["customer_name", "product_id"]},
            "remove_cart_item": {"type": "OBJECT", "properties": {"item_id": {"type": "INTEGER"}}, "required": ["item_id"]},
            "clear_customer_cart": {"type": "OBJECT", "properties": {"customer_name": {"type": "STRING"}}, "required": ["customer_name"]},
            "checkout_cart": {"type": "OBJECT", "properties": {"customer_name": {"type": "STRING"}, "shipping_address": {"type": "STRING"}, "customer_phone": {"type": "STRING", "nullable": True}}, "required": ["customer_name", "shipping_address"]},
            "track_order": {"type": "OBJECT", "properties": {"order_id": {"type": "INTEGER"}}, "required": ["order_id"]},
            "cancel_order": {"type": "OBJECT", "properties": {"order_id": {"type": "INTEGER"}}, "required": ["order_id"]},
        }
        return types.FunctionDeclaration(name=name, description=(fn.__doc__ or name), parameters=schemas[name])

    def reply(self, customer_id: str, message: str) -> str:
        """Process one message, allowing repeated function calls in one response cycle."""
        session = self.sessions.setdefault(customer_id, Session())
        contents: List[types.Content] = [self.system, *session.history, types.Content(role="user", parts=[types.Part(text=f"Customer ID: {customer_id}\nMessage: {message}")])]
        for _ in range(8):
            response = self.client.models.generate_content(model=self.model, contents=contents, config=types.GenerateContentConfig(tools=self.tool_declarations, temperature=0.2))
            contents.append(response.candidates[0].content)
            calls = [part.function_call for part in response.candidates[0].content.parts if part.function_call]
            if not calls:
                text = response.text or "I could not produce a response."
                session.history = contents[-12:]
                return text
            results = []
            for call in calls:
                try:
                    args = dict(call.args or {})
                    if call.name in {"get_customer_cart", "add_item_to_cart", "clear_customer_cart"}:
                        args.setdefault("customer_name", customer_id)
                    result = self.function_map[call.name](**args)
                except Exception as exc:
                    result = {"error": str(exc)}
                results.append(types.Part.from_function_response(name=call.name, response={"result": result}))
            contents.append(types.Content(role="user", parts=results))
        return "I couldn't complete that request safely. Please try again."


def build_agent() -> ShoppingAgent:
    """Construct the configured agent for CLI or WhatsApp adapters."""
    return ShoppingAgent()
