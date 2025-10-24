from services.order_service import OrderService
from services.customer_service import CustomerService
from services.restaurant_service import RestaurantService
from services.payment_service import PaymentService
from services.notification_service import NotificationService
from models.order_model import OrderStatus
from typing import Dict, List

class OrderSagaOrchestrator:
    """
    Orquestador de la Saga para el proceso de órdenes.
    
    Coordina los pasos:
    T1: Crear orden
    T2: Reservar inventario
    T3: Procesar pago
    
    Si falla en T3, ejecuta compensaciones:
    C1: Compensar inventario
    C2: Compensar orden
    """
    
    def __init__(self):
        self.order_service = OrderService()
        self.customer_service = CustomerService()
        self.restaurant_service = RestaurantService()
        self.payment_service = PaymentService()
        self.notification_service = NotificationService()
    
    def execute_order_saga(
        self,
        customer_id: str,
        restaurant_id: str,
        items: List[Dict],
        total_amount: float
    ) -> Dict:
        """
        Ejecuta la saga completa de creación de orden.
        
        Args:
            customer_id: ID del cliente
            restaurant_id: ID del restaurante
            items: Lista de items del pedido
            total_amount: Monto total de la orden
        
        Returns:
            Dict con el resultado de la saga
        """
        order = None
        
        try:
            print("\n" + "="*60)
            print("🚀 INICIANDO SAGA DE ORDEN")
            print("="*60 + "\n")
            
            # Validación previa
            if not self.customer_service.validate_customer(customer_id):
                return {
                    'success': False,
                    'message': 'Cliente no válido',
                    'order_id': None
                }
            
            # PASO T1: Crear orden
            print("\n--- PASO T1: CREAR ORDEN ---")
            order = self.order_service.create_order(
                customer_id=customer_id,
                restaurant_id=restaurant_id,
                items=items,
                total_amount=total_amount
            )
            
            # PASO T2: Reservar inventario
            print("\n--- PASO T2: RESERVAR INVENTARIO ---")
            inventory_reserved = self.restaurant_service.reserve_inventory(
                restaurant_id=restaurant_id,
                order_id=order.order_id,
                items=items
            )
            
            if not inventory_reserved:
                print("\n⚠️ FALLO EN T2: Inventario no disponible")
                self._compensate_saga(order.order_id, restaurant_id, step_failed='T2')
                return {
                    'success': False,
                    'message': 'Inventario no disponible',
                    'order_id': order.order_id
                }
            
            # Actualizar estado de la orden
            self.order_service.update_order_status(
                order.order_id,
                OrderStatus.INVENTORY_RESERVED.value,
                'inventory_reserved'
            )
            
            # PASO T3: Procesar pago
            print("\n--- PASO T3: PROCESAR PAGO ---")
            payment_processed = self.payment_service.process_payment(
                order_id=order.order_id,
                customer_id=customer_id,
                amount=total_amount
            )
            
            if not payment_processed:
                print("\n❌ FALLO EN T3: Error procesando pago")
                print("\n🔄 INICIANDO COMPENSACIÓN...")
                self._compensate_saga(order.order_id, restaurant_id, step_failed='T3')
                return {
                    'success': False,
                    'message': 'Error procesando pago',
                    'order_id': order.order_id
                }
            
            # Actualizar estado de la orden
            self.order_service.update_order_status(
                order.order_id,
                OrderStatus.PAYMENT_COMPLETED.value,
                'payment_completed'
            )
            
            # SAGA COMPLETADA EXITOSAMENTE
            print("\n" + "="*60)
            print("✅ SAGA COMPLETADA EXITOSAMENTE")
            print("="*60 + "\n")
            
            # Confirmar orden
            self.order_service.update_order_status(
                order.order_id,
                OrderStatus.CONFIRMED.value,
                'order_confirmed'
            )
            
            # Notificaciones
            self.notification_service.notify_order_confirmed(customer_id, order.order_id)
            self.notification_service.notify_restaurant(restaurant_id, order.order_id)
            
            return {
                'success': True,
                'message': 'Orden creada exitosamente',
                'order_id': order.order_id
            }
            
        except Exception as e:
            print(f"\n❌ ERROR INESPERADO: {str(e)}")
            if order:
                self._compensate_saga(order.order_id, restaurant_id, step_failed='EXCEPTION')
            return {
                'success': False,
                'message': f'Error inesperado: {str(e)}',
                'order_id': order.order_id if order else None
            }
    
    def _compensate_saga(self, order_id: str, restaurant_id: str, step_failed: str):
        """
        Ejecuta las transacciones de compensación en orden inverso.
        
        Si falla en T3:
        - C1: Compensar inventario
        - C2: Compensar orden
        """
        print("\n" + "="*60)
        print("🔄 EJECUTANDO COMPENSACIONES")
        print(f"Paso que falló: {step_failed}")
        print("="*60 + "\n")
        
        # Marcar orden como en compensación
        self.order_service.update_order_status(
            order_id,
            OrderStatus.COMPENSATING.value
        )
        
        # C1: Compensar inventario (si fue reservado)
        if step_failed in ['T3', 'EXCEPTION']:
            print("--- COMPENSACIÓN C1: LIBERAR INVENTARIO ---")
            self.restaurant_service.compensate_inventory(restaurant_id, order_id)
        
        # C2: Compensar orden
        print("\n--- COMPENSACIÓN C2: CANCELAR ORDEN ---")
        self.order_service.compensate_order(order_id)
        
        # Reembolsar pago si fue procesado (aunque en este caso no debería llegar aquí)
        if step_failed == 'EXCEPTION':
            self.payment_service.refund_payment(order_id)
        
        print("\n" + "="*60)
        print("✅ COMPENSACIONES COMPLETADAS")
        print("="*60 + "\n")
        
        # Notificar al cliente
        order = self.order_service.get_order(order_id)
        if order:
            self.notification_service.notify_order_failed(
                order.customer_id,
                order_id,
                f"Fallo en {step_failed}"
            )