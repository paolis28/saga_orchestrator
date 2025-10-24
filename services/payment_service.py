from database.mongo_client import MongoDBClient
from datetime import datetime
import uuid
from typing import Optional

class PaymentService:
    """
    Servicio que procesa pagos.
    T3: Realizar pago
    """
    
    def __init__(self):
        self.db = MongoDBClient().get_database()
        self.payments_collection = self.db['payments']
    
    def process_payment(self, order_id: str, customer_id: str, amount: float) -> bool:
        """
        T3: Procesa el pago de la orden
        Simula la llamada a un procesador de pagos externo
        """
        try:
            # Aquí simularíamos una llamada a Stripe, PayPal, etc.
            # Por ahora, simulamos que el pago se procesa correctamente
            
            payment_id = str(uuid.uuid4())
            
            payment_record = {
                'payment_id': payment_id,
                'order_id': order_id,
                'customer_id': customer_id,
                'amount': amount,
                'status': 'completed',
                'created_at': datetime.utcnow(),
                'payment_method': 'credit_card'  # Simulado
            }
            
            self.payments_collection.insert_one(payment_record)
            
            print(f"✅ T3: Pago procesado exitosamente para orden {order_id}")
            return True
            
        except Exception as e:
            print(f"❌ T3X: Error procesando pago para orden {order_id}: {str(e)}")
            return False
    
    def refund_payment(self, order_id: str) -> bool:
        """
        Compensa el pago (realiza un reembolso)
        Nota: En el diagrama esto sería parte de la compensación general
        """
        try:
            payment = self.payments_collection.find_one({'order_id': order_id})
            
            if not payment:
                print(f"⚠️ No se encontró pago para orden {order_id}")
                return True  # No hay nada que compensar
            
            # Registrar el reembolso
            self.payments_collection.update_one(
                {'order_id': order_id},
                {
                    '$set': {
                        'status': 'refunded',
                        'refunded_at': datetime.utcnow()
                    }
                }
            )
            
            print(f"🔄 Pago reembolsado para orden {order_id}")
            return True
            
        except Exception as e:
            print(f"❌ Error reembolsando pago: {str(e)}")
            return False