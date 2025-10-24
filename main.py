from orchestrator.order_orchestrator import OrderSagaOrchestrator
from database.mongo_client import MongoDBClient
from datetime import datetime
import json

def initialize_test_data():
    """Inicializa datos de prueba en la base de datos"""
    db = MongoDBClient().get_database()
    
    # Limpiar colecciones
    db['customers'].delete_many({})
    db['restaurants'].delete_many({})
    db['inventory'].delete_many({})
    db['orders'].delete_many({})
    db['payments'].delete_many({})
    
    # Crear cliente de prueba
    db['customers'].insert_one({
        'customer_id': 'CUST001',
        'name': 'Juan Pérez',
        'email': 'juan@example.com',
        'phone': '+52-999-123-4567',
        'active': True
    })
    
    # Crear restaurante de prueba
    db['restaurants'].insert_one({
        'restaurant_id': 'REST001',
        'name': 'Pizzería La Delicia',
        'address': 'Calle 60 x 47, Centro, Mérida',
        'active': True
    })
    
    # Crear inventario de prueba
    inventory_items = [
        {
            'restaurant_id': 'REST001',
            'item_id': 'ITEM001',
            'name': 'Pizza Margarita',
            'price': 150.00,
            'quantity': 10,
            'reservations': []
        },
        {
            'restaurant_id': 'REST001',
            'item_id': 'ITEM002',
            'name': 'Coca Cola 600ml',
            'price': 25.00,
            'quantity': 20,
            'reservations': []
        },
        {
            'restaurant_id': 'REST001',
            'item_id': 'ITEM003',
            'name': 'Pasta Alfredo',
            'price': 180.00,
            'quantity': 5,
            'reservations': []
        }
    ]
    
    db['inventory'].insert_many(inventory_items)
    
    print("✅ Datos de prueba inicializados\n")

def test_successful_saga():
    """Prueba una saga exitosa"""
    print("\n" + "#"*60)
    print("# TEST 1: SAGA EXITOSA")
    print("#"*60 + "\n")
    
    orchestrator = OrderSagaOrchestrator()
    
    items = [
        {
            'item_id': 'ITEM001',
            'name': 'Pizza Margarita',
            'quantity': 2,
            'price': 150.00
        },
        {
            'item_id': 'ITEM002',
            'name': 'Coca Cola 600ml',
            'quantity': 2,
            'price': 25.00
        }
    ]
    
    result = orchestrator.execute_order_saga(
        customer_id='CUST001',
        restaurant_id='REST001',
        items=items,
        total_amount=350.00
    )
    
    print("\n📊 RESULTADO:")
    print(json.dumps(result, indent=2))

def test_failed_saga_insufficient_inventory():
    """Prueba una saga que falla por inventario insuficiente"""
    print("\n" + "#"*60)
    print("# TEST 2: SAGA FALLIDA - INVENTARIO INSUFICIENTE")
    print("#"*60 + "\n")
    
    orchestrator = OrderSagaOrchestrator()
    
    # Intentar ordenar más items de los disponibles
    items = [
        {
            'item_id': 'ITEM003',
            'name': 'Pasta Alfredo',
            'quantity': 10,  # Solo hay 5 disponibles
            'price': 180.00
        }
    ]
    
    result = orchestrator.execute_order_saga(
        customer_id='CUST001',
        restaurant_id='REST001',
        items=items,
        total_amount=1800.00
    )
    
    print("\n📊 RESULTADO:")
    print(json.dumps(result, indent=2))

def test_failed_saga_payment_failure():
    """
    Prueba una saga que falla en el pago (T3).
    Esto requeriría modificar PaymentService para simular fallo.
    """
    print("\n" + "#"*60)
    print("# TEST 3: SAGA FALLIDA - ERROR EN PAGO (T3)")
    print("#"*60 + "\n")
    
    # Para simular fallo en T3, podrías modificar temporalmente
    # el PaymentService para que retorne False
    print("⚠️ Para este test, modifica temporalmente payment_service.process_payment()")
    print("   para que retorne False y simule un fallo en el pago.")

def main():
    """Función principal"""
    print("\n" + "="*60)
    print("🍕 SISTEMA DE COMIDA A DOMICILIO - PATRÓN SAGA")
    print("="*60 + "\n")
    
    # Inicializar datos de prueba
    initialize_test_data()
    
    # Ejecutar pruebas
    test_successful_saga()
    
    input("\nPresiona Enter para continuar con el siguiente test...")
    
    test_failed_saga_insufficient_inventory()
    
    input("\nPresiona Enter para ver información del test de fallo de pago...")
    
    test_failed_saga_payment_failure()
    
    print("\n" + "="*60)
    print("✅ PRUEBAS COMPLETADAS")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()