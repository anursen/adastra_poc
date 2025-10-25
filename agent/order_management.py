from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime
import json

@dataclass
class OrderItem:
    menu_item_id: int
    name: str
    price: float
    quantity: int
    special_instructions: Optional[str] = None
    
    @property
    def total_price(self) -> float:
        return self.price * self.quantity

@dataclass 
class CustomerInfo:
    name: str
    phone: str
    email: Optional[str] = None

@dataclass
class Order:
    order_id: str
    customer: CustomerInfo
    items: List[OrderItem] = field(default_factory=list)
    campaigns_applied: List[str] = field(default_factory=list)
    discount_amount: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"  # pending, confirmed, preparing, ready, completed
    
    @property
    def subtotal(self) -> float:
        return sum(item.total_price for item in self.items)
    
    @property
    def total(self) -> float:
        return max(0, self.subtotal - self.discount_amount)
    
    def add_item(self, item: OrderItem):
        self.items.append(item)
    
    def to_dict(self):
        return {
            "order_id": self.order_id,
            "customer": {
                "name": self.customer.name,
                "phone": self.customer.phone,
                "email": self.customer.email
            },
            "items": [
                {
                    "menu_item_id": item.menu_item_id,
                    "name": item.name,
                    "price": item.price,
                    "quantity": item.quantity,
                    "special_instructions": item.special_instructions,
                    "total_price": item.total_price
                }
                for item in self.items
            ],
            "campaigns_applied": self.campaigns_applied,
            "discount_amount": self.discount_amount,
            "subtotal": self.subtotal,
            "total": self.total,
            "created_at": self.created_at.isoformat(),
            "status": self.status
        }

# Simple in-memory order storage
class OrderManager:
    def __init__(self):
        self.orders = {}
        self.current_order_id = 1
    
    def create_order(self, customer: CustomerInfo) -> Order:
        order_id = f"ORD{self.current_order_id:04d}"
        self.current_order_id += 1
        order = Order(order_id=order_id, customer=customer)
        self.orders[order_id] = order
        return order
    
    def get_order(self, order_id: str) -> Optional[Order]:
        return self.orders.get(order_id)
    
    def save_order(self, order: Order):
        self.orders[order.order_id] = order
    
    def get_all_orders(self) -> List[Order]:
        return list(self.orders.values())

# Global order manager instance
order_manager = OrderManager()