from database.mongo_client import MongoDBClient
from typing import Optional, Dict, List

class RestaurantService:
    """
    Servicio que maneja información de restaurantes.
    T2: Actualizar inventario (reservar items)
    """
    
    def __init__(self):
        self.db = MongoDBClient().get_database()
        self.restaurants_collection = self.db['restaurants']
        self.inventory_collection = self.db['inventory']
    
    def check_availability(self, restaurant_id: str, items: List[Dict]) -> bool:
        """
        Verifica que el restaurante tenga disponibilidad de los items
        """
        for item in items:
            inventory = self.inventory_collection.find_one({
                'restaurant_id': restaurant_id,
                'item_id': item['item_id']
            })
            
            if not inventory or inventory.get('quantity', 0) < item['quantity']:
                print(f"❌ Item {item['item_id']} no disponible en cantidad requerida")
                return False
        
        return True
    
    def reserve_inventory(self, restaurant_id: str, order_id: str, items: List[Dict]) -> bool:
        """
        T2: Reserva el inventario para la orden
        """
        try:
            for item in items:
                # Reducir cantidad en inventario
                result = self.inventory_collection.update_one(
                    {
                        'restaurant_id': restaurant_id,
                        'item_id': item['item_id'],
                        'quantity': {'$gte': item['quantity']}  # Solo si hay suficiente
                    },
                    {
                        '$inc': {'quantity': -item['quantity']},
                        '$push': {
                            'reservations': {
                                'order_id': order_id,
                                'quantity': item['quantity']
                            }
                        }
                    }
                )
                
                if result.modified_count == 0:
                    # Si falla, compensar los items ya reservados
                    self._rollback_reservations(restaurant_id, order_id, items[:items.index(item)])
                    return False
            
            print(f"✅ T2: Inventario reservado para orden {order_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error reservando inventario: {str(e)}")
            return False
    
    def compensate_inventory(self, restaurant_id: str, order_id: str) -> bool:
        """
        C1: Compensa el inventario (libera las reservas)
        """
        try:
            # Buscar todas las reservas de esta orden
            inventory_items = self.inventory_collection.find({
                'restaurant_id': restaurant_id,
                'reservations.order_id': order_id
            })
            
            for item in inventory_items:
                # Encontrar la reserva específica
                reservation = next(
                    (r for r in item.get('reservations', []) if r['order_id'] == order_id),
                    None
                )
                
                if reservation:
                    # Devolver cantidad al inventario
                    self.inventory_collection.update_one(
                        {
                            'restaurant_id': restaurant_id,
                            'item_id': item['item_id']
                        },
                        {
                            '$inc': {'quantity': reservation['quantity']},
                            '$pull': {'reservations': {'order_id': order_id}}
                        }
                    )
            
            print(f"🔄 C1: Inventario compensado para orden {order_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error compensando inventario: {str(e)}")
            return False
    
    def _rollback_reservations(self, restaurant_id: str, order_id: str, items: List[Dict]):
        """Método auxiliar para revertir reservas parciales"""
        for item in items:
            self.inventory_collection.update_one(
                {'restaurant_id': restaurant_id, 'item_id': item['item_id']},
                {
                    '$inc': {'quantity': item['quantity']},
                    '$pull': {'reservations': {'order_id': order_id}}
                }
            )