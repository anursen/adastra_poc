import requests
from typing import Dict, Any, Optional
import sys
from pathlib import Path

# Add parent directory to path to import models
sys.path.append(str(Path(__file__).parent.parent))

from models import OrderItem, CustomerInfo, order_manager


class OrderAdapter:
    """Adapter for order-related operations."""
    
    def __init__(self, api_base_url: str = "http://localhost:8000"):
        self.api_base_url = api_base_url
    
    def create_order(self, customer_name: str, customer_phone: str, customer_email: Optional[str] = None) -> Dict[str, Any]:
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

    def add_item_to_order(self, order_id: str, menu_item_id: int, quantity: int, special_instructions: Optional[str] = None) -> Dict[str, Any]:
        """Add an item to an existing order."""
        try:
            order = order_manager.get_order(order_id)
            if not order:
                return {"error": f"Order {order_id} not found"}
            
            # Get menu item details from API
            response = requests.get(f"{self.api_base_url}/menu/{menu_item_id}")
            response.raise_for_status()
            item_response = response.json()
            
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

    def get_order_summary(self, order_id: str) -> Dict[str, Any]:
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

    def calculate_order_with_campaigns(self, order_id: str) -> Dict[str, Any]:
        """Calculate order total with applicable campaigns applied."""
        try:
            order = order_manager.get_order(order_id)
            if not order:
                return {"error": f"Order {order_id} not found"}
            
            # Get active campaigns
            response = requests.get(f"{self.api_base_url}/campaigns/active")
            response.raise_for_status()
            campaigns_response = response.json()
            
            applicable_campaigns = []
            total_discount = 0.0
            
            for campaign in campaigns_response.get("campaigns", []):
                # Check if any order items match campaign categories
                for item in order.items:
                    item_response = requests.get(f"{self.api_base_url}/menu/{item.menu_item_id}")
                    if item_response.status_code == 200:
                        item_details = item_response.json()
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

    def update_customer_contact_info(self, order_id: str, customer_name: str, customer_phone: str, customer_email: Optional[str] = None) -> Dict[str, Any]:
        """Update customer contact information for an existing order."""
        try:
            order = order_manager.get_order(order_id)
            if not order:
                return {"error": "Order not found"}
            
            # Update customer contact info
            order.customer.name = customer_name
            order.customer.phone = customer_phone
            if customer_email:
                order.customer.email = customer_email
            
            order_manager.save_order(order)
            
            return {
                "success": True,
                "order_id": order_id,
                "customer_updated": True,
                "customer": {
                    "name": order.customer.name,
                    "phone": order.customer.phone,
                    "email": order.customer.email
                }
            }
            
        except Exception as e:
            return {"error": f"Failed to update customer info: {str(e)}"}

    def finalize_order(self, order_id: str) -> Dict[str, Any]:
        """Finalize an order after all information is collected and validated."""
        try:
            order = order_manager.get_order(order_id)
            if not order:
                return {"error": "Order not found"}
            
            # Check if order has items
            if not order.items:
                return {"error": "Cannot finalize order: No items in order"}
            
            # Check if customer info is complete
            if not order.customer.name or not order.customer.phone:
                return {"error": "Cannot finalize order: Customer name and phone required"}
            
            # Check delivery validation for delivery orders
            if order.order_type == "delivery" and not order.delivery_validated:
                return {"error": "Cannot finalize order: Delivery address must be validated"}
            
            # Update order status
            order.status = "confirmed"
            order_manager.save_order(order)
            
            return {
                "success": True,
                "order_id": order_id,
                "status": "confirmed",
                "order_summary": order.to_dict()
            }
            
        except Exception as e:
            return {"error": f"Failed to finalize order: {str(e)}"}