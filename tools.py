"""Typed tool layer for the e-commerce backend.

Each function is intentionally small and deterministic so the agent can call the
same business operations from WhatsApp or the terminal simulator.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import requests


API_BASE_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:8000").rstrip("/")


def _request(method: str, path: str, **kwargs: Any) -> Any:
    """Call the backend and turn HTTP failures into useful agent-facing errors."""
    response = requests.request(method, f"{API_BASE_URL}{path}", timeout=15, **kwargs)
    if not response.ok:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise RuntimeError(f"Backend error ({response.status_code}): {detail}")
    return response.json() if response.content else {"message": "ok"}


def list_categories() -> List[Dict[str, Any]]:
    """List all store categories currently available."""
    return _request("GET", "/categories")


def search_products(keyword: str = "", category_id: Optional[int] = None, in_stock_only: bool = True) -> List[Dict[str, Any]]:
    """Search products by name/category and optionally keep only stocked items."""
    params: Dict[str, Any] = {"search": keyword or None, "category_id": category_id, "in_stock_only": in_stock_only}
    return _request("GET", "/products", params={k: v for k, v in params.items() if v is not None})


def get_product_details(product_id: int) -> Dict[str, Any]:
    """Return a product's description, price, category id, and live stock."""
    return _request("GET", f"/products/{product_id}")


def get_customer_cart(customer_name: str) -> Dict[str, Any]:
    """Return all cart lines and the live total for a WhatsApp customer id."""
    return _request("GET", f"/cart/{customer_name}")


def add_item_to_cart(customer_name: str, product_id: int, quantity: int = 1) -> Dict[str, Any]:
    """Add a quantity to a customer's cart after the backend checks stock."""
    return _request("POST", "/cart/items", json={"customer_name": customer_name, "product_id": product_id, "quantity": quantity})


def remove_cart_item(item_id: int) -> Dict[str, Any]:
    """Remove one cart line by its line identifier."""
    return _request("DELETE", f"/cart/items/{item_id}")


def clear_customer_cart(customer_name: str) -> Dict[str, Any]:
    """Clear every cart line belonging to a customer."""
    return _request("DELETE", f"/cart/{customer_name}")


def checkout_cart(customer_name: str, shipping_address: str, customer_phone: Optional[str] = None) -> Dict[str, Any]:
    """Checkout a cart, deduct real stock, and create an order."""
    return _request("POST", "/orders/checkout", json={"customer_name": customer_name, "customer_phone": customer_phone, "shipping_address": shipping_address})


def track_order(order_id: int) -> Dict[str, Any]:
    """Return the current status and lines of an order."""
    return _request("GET", f"/orders/{order_id}")


def cancel_order(order_id: int) -> Dict[str, Any]:
    """Cancel an active order and let the backend restore reserved stock."""
    return _request("PUT", f"/orders/{order_id}/cancel")
