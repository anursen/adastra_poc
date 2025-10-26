import requests
from typing import Dict, Any, Optional
import sys
from pathlib import Path

# Add parent directory to path to import models
sys.path.append(str(Path(__file__).parent.parent))

from models import order_manager


class DeliveryAdapter:
    """Adapter for delivery and serving area related operations."""
    
    def __init__(self, api_base_url: str = "http://localhost:8000"):
        self.api_base_url = api_base_url

    def get_serving_areas(self, area_type: Optional[str] = None) -> Dict[str, Any]:
        """Get all serving areas, optionally filtered by type (delivery, pickup, both)."""
        try:
            params = {}
            if area_type:
                params['area_type'] = area_type
                
            response = requests.get(f"{self.api_base_url}/serving-areas", params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch serving areas: {str(e)}"}

    def get_serving_area(self, area_id: int) -> Dict[str, Any]:
        """Get details for a specific serving area by ID."""
        try:
            response = requests.get(f"{self.api_base_url}/serving-areas/{area_id}")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch serving area: {str(e)}"}

    def check_delivery_availability(self, zip_code: Optional[str] = None, city: Optional[str] = None, address: Optional[str] = None) -> Dict[str, Any]:
        """Check if delivery or pickup is available for a given location."""
        try:
            data = {}
            if zip_code:
                data['zip_code'] = zip_code
            if city:
                data['city'] = city
            if address:
                data['address'] = address
                
            response = requests.post(f"{self.api_base_url}/serving-areas/check", json=data)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to check delivery availability: {str(e)}"}

    def get_delivery_zones(self) -> Dict[str, Any]:
        """Get all delivery zones across all serving areas."""
        try:
            response = requests.get(f"{self.api_base_url}/delivery-zones")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch delivery zones: {str(e)}"}

    def validate_delivery_address(self, zip_code: str, address: str, city: Optional[str] = None) -> Dict[str, Any]:
        """Validate if delivery is available to the given address and get delivery details."""
        try:
            data = {
                "zip_code": zip_code,
                "address": address
            }
            if city:
                data["city"] = city
                
            response = requests.post(f"{self.api_base_url}/serving-areas/check", json=data)
            response.raise_for_status()
            result = response.json()
            
            # Add validation status
            result["validation_successful"] = result.get("can_deliver", False) or result.get("can_pickup", False)
            
            return result
        except requests.RequestException as e:
            return {"error": f"Failed to validate delivery address: {str(e)}", "validation_successful": False}

    def update_order_delivery_info(self, order_id: str, delivery_address: str, zip_code: str, city: Optional[str] = None, order_type: str = "delivery") -> Dict[str, Any]:
        """Update order with delivery information after validation."""
        try:
            order = order_manager.get_order(order_id)
            if not order:
                return {"error": "Order not found"}
            
            # Validate delivery first
            validation = self.validate_delivery_address(zip_code, delivery_address, city)
            
            if validation.get("validation_successful"):
                # Update customer info
                order.customer.delivery_address = delivery_address
                order.customer.zip_code = zip_code
                order.customer.city = city
                
                # Update order delivery info
                order.order_type = order_type
                order.delivery_validated = True
                order.delivery_zone = validation.get("nearest_zone")
                
                if order_type == "delivery" and validation.get("delivery_fee"):
                    order.delivery_fee = validation.get("delivery_fee", 0.0)
                else:
                    order.delivery_fee = 0.0
                
                order_manager.save_order(order)
                
                return {
                    "success": True,
                    "order_id": order_id,
                    "delivery_validated": True,
                    "delivery_fee": order.delivery_fee,
                    "estimated_delivery_time": validation.get("estimated_delivery_time"),
                    "order_type": order_type,
                    "total": order.total,
                    "validation_details": validation
                }
            else:
                return {
                    "success": False,
                    "delivery_validated": False,
                    "message": validation.get("message", "Delivery not available to this address"),
                    "validation_details": validation
                }
                
        except Exception as e:
            return {"error": f"Failed to update order delivery info: {str(e)}"}