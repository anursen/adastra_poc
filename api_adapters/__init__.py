"""
API Adapters package - Bridge between restaurant API and AI agent.
This package contains tools that adapt the restaurant API responses
into a format suitable for the AI agent to use.
"""

from .menu_adapter import MenuAdapter
from .order_adapter import OrderAdapter
from .delivery_adapter import DeliveryAdapter

__all__ = ['MenuAdapter', 'OrderAdapter', 'DeliveryAdapter']