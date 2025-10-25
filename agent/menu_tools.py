import requests
import json
from typing import List, Dict, Any, Optional
from order_management import OrderItem, CustomerInfo, order_manager

# Base URL for the menu API
API_BASE_URL = "http://localhost:8000"

def get_menu(category: Optional[str] = None) -> Dict[str, Any]:
    """Get menu items, optionally filtered by category."""
    try:
        params = {}
        if category:
            params['category'] = category
            
        response = requests.get(f"{API_BASE_URL}/menu", params=params)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch menu: {str(e)}"}

def get_menu_item(item_id: int) -> Dict[str, Any]:
    """Get details for a specific menu item by ID."""
    try:
        response = requests.get(f"{API_BASE_URL}/menu/{item_id}")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch menu item: {str(e)}"}

def get_menu_categories() -> Dict[str, Any]:
    """Get all available menu categories."""
    try:
        response = requests.get(f"{API_BASE_URL}/categories")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch categories: {str(e)}"}

def get_restaurant_info() -> Dict[str, Any]:
    """Get restaurant metadata including contact info, hours, and details."""
    try:
        response = requests.get(f"{API_BASE_URL}/restaurant")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch restaurant info: {str(e)}"}

def get_active_campaigns() -> Dict[str, Any]:
    """Get all currently active campaigns and promotions."""
    try:
        response = requests.get(f"{API_BASE_URL}/campaigns/active")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch campaigns: {str(e)}"}

def get_campaigns_for_category(category: str) -> Dict[str, Any]:
    """Get campaigns applicable to a specific menu category."""
    try:
        response = requests.get(f"{API_BASE_URL}/campaigns/category/{category}")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch campaigns for category: {str(e)}"}

def create_order(customer_name: str, customer_phone: str, customer_email: Optional[str] = None) -> Dict[str, Any]:
    """Create a new order for a customer."""
    try:
        customer = CustomerInfo(
            name=customer_name,
            phone=customer_phone,
            email=customer_email
        )
        order = order_manager.create_order(customer)
        return {
            "success": True,
            "order_id": order.order_id,
            "message": f"Order {order.order_id} created for {customer_name}"
        }
    except Exception as e:
        return {"error": f"Failed to create order: {str(e)}"}

def add_item_to_order(order_id: str, menu_item_id: int, quantity: int, special_instructions: Optional[str] = None) -> Dict[str, Any]:
    """Add an item to an existing order."""
    try:
        order = order_manager.get_order(order_id)
        if not order:
            return {"error": f"Order {order_id} not found"}
        
        # Get menu item details
        item_response = get_menu_item(menu_item_id)
        if "error" in item_response:
            return item_response
        
        order_item = OrderItem(
            menu_item_id=menu_item_id,
            name=item_response["name"],
            price=item_response["price"],
            quantity=quantity,
            special_instructions=special_instructions
        )
        
        order.add_item(order_item)
        order_manager.save_order(order)
        
        return {
            "success": True,
            "message": f"Added {quantity}x {item_response['name']} to order {order_id}",
            "item_total": order_item.total_price,
            "order_subtotal": order.subtotal
        }
    except Exception as e:
        return {"error": f"Failed to add item to order: {str(e)}"}

def get_order_summary(order_id: str) -> Dict[str, Any]:
    """Get complete summary of an order."""
    try:
        order = order_manager.get_order(order_id)
        if not order:
            return {"error": f"Order {order_id} not found"}
        
        return {
            "success": True,
            "order": order.to_dict()
        }
    except Exception as e:
        return {"error": f"Failed to get order summary: {str(e)}"}

def calculate_order_with_campaigns(order_id: str) -> Dict[str, Any]:
    """Calculate order total with applicable campaigns applied."""
    try:
        order = order_manager.get_order(order_id)
        if not order:
            return {"error": f"Order {order_id} not found"}
        
        # Get active campaigns
        campaigns_response = get_active_campaigns()
        if "error" in campaigns_response:
            return campaigns_response
        
        applicable_campaigns = []
        total_discount = 0.0
        
        for campaign in campaigns_response.get("campaigns", []):
            # Check if any order items match campaign categories
            for item in order.items:
                item_details = get_menu_item(item.menu_item_id)
                if "error" not in item_details:
                    item_category = item_details.get("category", "")
                    if item_category in campaign.get("applicable_categories", []):
                        # Calculate discount (simplified)
                        discount = item.total_price * (campaign.get("discount_percentage", 0) / 100)
                        if campaign.get("max_discount_amount"):
                            discount = min(discount, campaign["max_discount_amount"])
                        total_discount += discount
                        applicable_campaigns.append(campaign["name"])
        
        order.discount_amount = total_discount
        order.campaigns_applied = list(set(applicable_campaigns))
        order_manager.save_order(order)
        
        return {
            "success": True,
            "order_id": order_id,
            "subtotal": order.subtotal,
            "discount_amount": order.discount_amount,
            "total": order.total,
            "campaigns_applied": order.campaigns_applied
        }
    except Exception as e:
        return {"error": f"Failed to calculate order with campaigns: {str(e)}"}

def get_serving_areas(area_type: Optional[str] = None) -> Dict[str, Any]:
    """Get all serving areas, optionally filtered by type (delivery, pickup, both)."""
    try:
        params = {}
        if area_type:
            params['area_type'] = area_type
            
        response = requests.get(f"{API_BASE_URL}/serving-areas", params=params)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch serving areas: {str(e)}"}

def get_serving_area(area_id: int) -> Dict[str, Any]:
    """Get details for a specific serving area by ID."""
    try:
        response = requests.get(f"{API_BASE_URL}/serving-areas/{area_id}")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch serving area: {str(e)}"}

def check_delivery_availability(zip_code: Optional[str] = None, city: Optional[str] = None, address: Optional[str] = None) -> Dict[str, Any]:
    """Check if delivery or pickup is available for a given location."""
    try:
        data = {}
        if zip_code:
            data['zip_code'] = zip_code
        if city:
            data['city'] = city
        if address:
            data['address'] = address
            
        response = requests.post(f"{API_BASE_URL}/serving-areas/check", json=data)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to check delivery availability: {str(e)}"}

def get_delivery_zones() -> Dict[str, Any]:
    """Get all delivery zones across all serving areas."""
    try:
        response = requests.get(f"{API_BASE_URL}/delivery-zones")
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        return {"error": f"Failed to fetch delivery zones: {str(e)}"}