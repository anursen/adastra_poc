import requests
from typing import Dict, Any, Optional


class MenuAdapter:
    """Adapter for menu-related API calls."""
    
    def __init__(self, api_base_url: str = "http://localhost:8000"):
        self.api_base_url = api_base_url
    
    def get_menu(self, category: Optional[str] = None) -> Dict[str, Any]:
        """Get menu items, optionally filtered by category."""
        try:
            params = {}
            if category:
                params['category'] = category
                
            response = requests.get(f"{self.api_base_url}/menu", params=params)
            
            if response.status_code == 404:
                return {
                    "error": f"Category '{category}' not found. Please use get_menu_categories() to see available categories.",
                    "suggestion": "try_get_menu_categories"
                }
            
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch menu: {str(e)}"}

    def get_menu_item(self, item_id: int) -> Dict[str, Any]:
        """Get details for a specific menu item by ID."""
        try:
            response = requests.get(f"{self.api_base_url}/menu/{item_id}")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch menu item: {str(e)}"}

    def get_menu_categories(self) -> Dict[str, Any]:
        """Get all available menu categories."""
        try:
            response = requests.get(f"{self.api_base_url}/categories")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch categories: {str(e)}"}

    def get_restaurant_info(self) -> Dict[str, Any]:
        """Get restaurant metadata including contact info, hours, and details."""
        try:
            response = requests.get(f"{self.api_base_url}/restaurant")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch restaurant info: {str(e)}"}

    def get_active_campaigns(self) -> Dict[str, Any]:
        """Get all currently active campaigns and promotions."""
        try:
            response = requests.get(f"{self.api_base_url}/campaigns/active")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch campaigns: {str(e)}"}

    def get_campaigns_for_category(self, category: str) -> Dict[str, Any]:
        """Get campaigns applicable to a specific menu category."""
        try:
            response = requests.get(f"{self.api_base_url}/campaigns/category/{category}")
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            return {"error": f"Failed to fetch campaigns for category: {str(e)}"}