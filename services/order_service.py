from database.mongo_client import MongoDBClient
from models.order_model import Order, OrderStatus
from typing import Optional
import uuid
from datetime import datetime

class OrderService:
    """
    Servicio que maneja las operaciones de órdenes.
    T1: Crear orden
    """
    
    def __init__(self):
        self.db = MongoDBClient().get_database()
        self.orders_collection = self.db['orders']
    
    def create_order(self, customer_id: str, restaurant_id: str, items: list, total_amount: float) -> Order:
        """
        T1: Crea una nueva orden (primer paso de la saga)
        """
        order_id = str(uuid.uuid4())
        
        order = Order(
            order_id=order_id,
            customer_id=customer_id,
            restaurant_id=restaurant_id,
            items=items,
            total_amount=total_amount,
            status=OrderStatus.PENDING.value
        )
        
        # Guardar en base de datos
        self.orders_collection.insert_one(order.to_dict())
        
        print(f"✅ T1: Orden {order_id} creada exitosamente")
        return order
    
    def update_order_status(self, order_id: str, status: str, step_completed: Optional[str] = None):
        """Actualiza el estado de la orden"""
        update_data = {
            'status': status,
            'updated_at': datetime.utcnow()
        }
        
        if step_completed:
            self.orders_collection.update_one(
                {'order_id': order_id},
                {
                    '$set': update_data,
                    '$push': {'saga_steps_completed': step_completed}
                }
            )
        else:
            self.orders_collection.update_one(
                {'order_id': order_id},
                {'$set': update_data}
            )
    
    def get_order(self, order_id: str) -> Optional[Order]:
        """Obtiene una orden por su ID"""
        order_data = self.orders_collection.find_one({'order_id': order_id})
        if order_data:
            return Order.from_dict(order_data)
        return None
    
    def compensate_order(self, order_id: str) -> bool:
        """
        C2: Compensa la orden (cancela la orden)
        """
        try:
            self.orders_collection.update_one(
                {'order_id': order_id},
                {
                    '$set': {
                        'status': OrderStatus.COMPENSATED.value,
                        'updated_at': datetime.utcnow()
                    },
                    '$push': {'compensation_steps_completed': 'order_cancelled'}
                }
            )
            print(f"🔄 C2: Orden {order_id} cancelada (compensación)")
            return True
        except Exception as e:
            print(f"❌ Error compensando orden {order_id}: {str(e)}")
            return False