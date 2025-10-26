from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class OrderItem:
    """Represents an item in a customer's order."""
    menu_item_id: int
    name: str
    price: float
    quantity: int
    special_instructions: Optional[str] = None
    
    @property
    def total_price(self) -> float:
        """Calculate the total price for this item (price * quantity)."""
        return self.price * self.quantity


@dataclass 
class CustomerInfo:
    """Represents customer information for orders."""
    name: str
    phone: str
    email: Optional[str] = None
    delivery_address: Optional[str] = None
    zip_code: Optional[str] = None
    city: Optional[str] = None


@dataclass
class Order:
    """Represents a complete customer order."""
    order_id: str
    customer: CustomerInfo
    items: List[OrderItem] = field(default_factory=list)
    campaigns_applied: List[str] = field(default_factory=list)
    discount_amount: float = 0.0
    delivery_fee: float = 0.0
    delivery_validated: bool = False
    delivery_zone: Optional[str] = None
    order_type: str = "pickup"  # "delivery" or "pickup"
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"  # pending, confirmed, preparing, ready, completed
    
    @property
    def subtotal(self) -> float:
        """Calculate the subtotal of all items in the order."""
        return sum(item.total_price for item in self.items)
    
    @property
    def total(self) -> float:
        """Calculate the final total including discounts and delivery fees."""
        return max(0, self.subtotal - self.discount_amount + self.delivery_fee)
    
    def add_item(self, item: OrderItem):
        """Add an item to the order."""
        self.items.append(item)
    
    def to_dict(self):
        """Convert the order to a dictionary for serialization."""
        return {
            "order_id": self.order_id,
            "customer": {
                "name": self.customer.name,
                "phone": self.customer.phone,
                "email": self.customer.email,
                "delivery_address": self.customer.delivery_address,
                "zip_code": self.customer.zip_code,
                "city": self.customer.city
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
            "delivery_fee": self.delivery_fee,
            "delivery_validated": self.delivery_validated,
            "delivery_zone": self.delivery_zone,
            "order_type": self.order_type,
            "subtotal": self.subtotal,
            "total": self.total,
            "created_at": self.created_at.isoformat(),
            "status": self.status
        }