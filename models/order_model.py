from datetime import datetime
from typing import List, Dict, Optional
from enum import Enum

class OrderStatus(Enum):
    """Estados posibles de una orden"""
    PENDING = "pending"
    INVENTORY_RESERVED = "inventory_reserved"
    PAYMENT_COMPLETED = "payment_completed"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    COMPENSATING = "compensating"
    COMPENSATED = "compensated"

class Order:
    """
    Modelo de datos para una orden de comida.
    Representa el estado de una transacción Saga.
    """
    
    def __init__(
        self,
        order_id: str,
        customer_id: str,
        restaurant_id: str,
        items: List[Dict],
        total_amount: float,
        status: str = OrderStatus.PENDING.value
    ):
        self.order_id = order_id
        self.customer_id = customer_id
        self.restaurant_id = restaurant_id
        self.items = items  # [{"item_id": "123", "name": "Pizza", "quantity": 2, "price": 15.99}]
        self.total_amount = total_amount
        self.status = status
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
        self.saga_steps_completed = []  # Lista de pasos completados
        self.compensation_steps_completed = []  # Lista de compensaciones ejecutadas
    
    def to_dict(self) -> Dict:
        """Convierte el objeto a diccionario para MongoDB"""
        return {
            'order_id': self.order_id,
            'customer_id': self.customer_id,
            'restaurant_id': self.restaurant_id,
            'items': self.items,
            'total_amount': self.total_amount,
            'status': self.status,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'saga_steps_completed': self.saga_steps_completed,
            'compensation_steps_completed': self.compensation_steps_completed
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Order':
        """Crea un objeto Order desde un diccionario"""
        order = Order(
            order_id=data['order_id'],
            customer_id=data['customer_id'],
            restaurant_id=data['restaurant_id'],
            items=data['items'],
            total_amount=data['total_amount'],
            status=data.get('status', OrderStatus.PENDING.value)
        )
        order.created_at = data.get('created_at', datetime.utcnow())
        order.updated_at = data.get('updated_at', datetime.utcnow())
        order.saga_steps_completed = data.get('saga_steps_completed', [])
        order.compensation_steps_completed = data.get('compensation_steps_completed', [])
        return order