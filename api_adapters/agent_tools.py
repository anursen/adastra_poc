"""
Agent tools that bridge the API adapters to the AI agent.
These functions are designed to be called by the AI agent and use
the API adapters to interact with the restaurant API.
"""

from typing import Dict, Any, Optional
from .menu_adapter import MenuAdapter
from .order_adapter import OrderAdapter
from .delivery_adapter import DeliveryAdapter
from .talk_time_adapter import TalkTimeAdapter

# Initialize adapters
menu_adapter = MenuAdapter()
order_adapter = OrderAdapter()
delivery_adapter = DeliveryAdapter()
talk_time_adapter = TalkTimeAdapter()

# Menu-related functions
def get_menu(category: Optional[str] = None) -> Dict[str, Any]:
    """Get menu items, optionally filtered by category."""
    return menu_adapter.get_menu(category)

def get_menu_item(item_id: int) -> Dict[str, Any]:
    """Get details for a specific menu item by ID."""
    return menu_adapter.get_menu_item(item_id)

def get_menu_categories() -> Dict[str, Any]:
    """Get all available menu categories."""
    return menu_adapter.get_menu_categories()

def get_restaurant_info() -> Dict[str, Any]:
    """Get restaurant metadata including contact info, hours, and details."""
    return menu_adapter.get_restaurant_info()

def get_active_campaigns() -> Dict[str, Any]:
    """Get all currently active campaigns and promotions."""
    return menu_adapter.get_active_campaigns()

def get_campaigns_for_category(category: str) -> Dict[str, Any]:
    """Get campaigns applicable to a specific menu category."""
    return menu_adapter.get_campaigns_for_category(category)

# Order-related functions
def create_order(customer_name: str, customer_phone: str, customer_email: Optional[str] = None) -> Dict[str, Any]:
    """Create a new order for a customer."""
    return order_adapter.create_order(customer_name, customer_phone, customer_email)

def add_item_to_order(order_id: str, menu_item_id: int, quantity: int, special_instructions: Optional[str] = None) -> Dict[str, Any]:
    """Add an item to an existing order."""
    return order_adapter.add_item_to_order(order_id, menu_item_id, quantity, special_instructions)

def get_order_summary(order_id: str) -> Dict[str, Any]:
    """Get complete summary of an order."""
    return order_adapter.get_order_summary(order_id)

def calculate_order_with_campaigns(order_id: str) -> Dict[str, Any]:
    """Calculate order total with applicable campaigns applied."""
    return order_adapter.calculate_order_with_campaigns(order_id)

def update_customer_contact_info(order_id: str, customer_name: str, customer_phone: str, customer_email: Optional[str] = None) -> Dict[str, Any]:
    """Update customer contact information for an existing order."""
    return order_adapter.update_customer_contact_info(order_id, customer_name, customer_phone, customer_email)

def finalize_order(order_id: str) -> Dict[str, Any]:
    """Finalize an order after all information is collected and validated."""
    return order_adapter.finalize_order(order_id)

# Delivery-related functions
def get_serving_areas(area_type: Optional[str] = None) -> Dict[str, Any]:
    """Get all serving areas, optionally filtered by type (delivery, pickup, both)."""
    return delivery_adapter.get_serving_areas(area_type)

def get_serving_area(area_id: int) -> Dict[str, Any]:
    """Get details for a specific serving area by ID."""
    return delivery_adapter.get_serving_area(area_id)

def check_delivery_availability(zip_code: Optional[str] = None, city: Optional[str] = None, address: Optional[str] = None) -> Dict[str, Any]:
    """Check if delivery or pickup is available for a given location."""
    return delivery_adapter.check_delivery_availability(zip_code, city, address)

def get_delivery_zones() -> Dict[str, Any]:
    """Get all delivery zones across all serving areas."""
    return delivery_adapter.get_delivery_zones()

def validate_delivery_address(zip_code: str, address: str, city: Optional[str] = None) -> Dict[str, Any]:
    """Validate if delivery is available to the given address and get delivery details."""
    return delivery_adapter.validate_delivery_address(zip_code, address, city)

def update_order_delivery_info(order_id: str, delivery_address: str, zip_code: str, city: Optional[str] = None, order_type: str = "delivery") -> Dict[str, Any]:
    """Update order with delivery information after validation."""
    return delivery_adapter.update_order_delivery_info(order_id, delivery_address, zip_code, city, order_type)

# Talk time functions
def start_conversation_timing(threshold_minutes: int = 5) -> Dict[str, Any]:
    """Start tracking conversation time with specified threshold."""
    return talk_time_adapter.start_conversation(threshold_minutes)

def reset_conversation_timing() -> Dict[str, Any]:
    """Reset conversation timing."""
    return talk_time_adapter.reset_conversation()

def get_talk_time_status() -> Dict[str, Any]:
    """Get comprehensive talk time status."""
    return talk_time_adapter.get_talk_time_status()

def get_current_talk_time() -> Dict[str, Any]:
    """Get current talk time in minutes."""
    return talk_time_adapter.get_current_talk_time()