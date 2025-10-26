from typing import List, Optional
from .order_models import Order, CustomerInfo


class OrderManager:
    """Manages order creation, storage, and retrieval."""
    
    def __init__(self):
        self.orders = {}
        self.current_order_id = 1
    
    def create_order(self, customer: CustomerInfo) -> Order:
        """Create a new order for the given customer."""
        order_id = f"ORD{self.current_order_id:04d}"
        self.current_order_id += 1
        order = Order(order_id=order_id, customer=customer)
        self.orders[order_id] = order
        return order
    
    def get_order(self, order_id: str) -> Optional[Order]:
        """Retrieve an order by its ID."""
        return self.orders.get(order_id)
    
    def save_order(self, order: Order):
        """Save or update an order."""
        self.orders[order.order_id] = order
    
    def get_all_orders(self) -> List[Order]:
        """Get all orders."""
        return list(self.orders.values())


# Global order manager instance
order_manager = OrderManager()