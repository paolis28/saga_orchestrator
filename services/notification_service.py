from datetime import datetime

class NotificationService:
    """
    Servicio para enviar notificaciones a clientes y restaurantes.
    """
    
    def __init__(self):
        pass
    
    def notify_order_confirmed(self, customer_id: str, order_id: str):
        """Notifica al cliente que su orden fue confirmada"""
        print(f"📧 Notificación enviada a cliente {customer_id}: Orden {order_id} confirmada")
        # Aquí integrarías con servicios como SendGrid, Twilio, etc.
    
    def notify_order_failed(self, customer_id: str, order_id: str, reason: str):
        """Notifica al cliente que su orden falló"""
        print(f"📧 Notificación enviada a cliente {customer_id}: Orden {order_id} falló. Razón: {reason}")
    
    def notify_restaurant(self, restaurant_id: str, order_id: str):
        """Notifica al restaurante sobre una nueva orden"""
        print(f"📧 Notificación enviada a restaurante {restaurant_id}: Nueva orden {order_id}")